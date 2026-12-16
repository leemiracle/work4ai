# Page: DeepStream SDK Overview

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

# Page: Getting Started & Build System

# Getting Started & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [scripts/install.sh](scripts/install.sh)
- [scripts/install_artifacts.sh](scripts/install_artifacts.sh)
- [scripts/install_opensource_deps.sh](scripts/install_opensource_deps.sh)
- [scripts/prepare_ds_triton_model_repo.sh](scripts/prepare_ds_triton_model_repo.sh)
- [scripts/prepare_ds_triton_tao_model_repo.sh](scripts/prepare_ds_triton_tao_model_repo.sh)
- [scripts/triton_backend_setup.sh](scripts/triton_backend_setup.sh)
- [scripts/uninstall.sh](scripts/uninstall.sh)
- [skills/deepstream-sop/references/license.txt](skills/deepstream-sop/references/license.txt)
- [src/gst-plugins/gst-nvdsvideotemplate/customlib_impl/Makefile](src/gst-plugins/gst-nvdsvideotemplate/customlib_impl/Makefile)

</details>



## Purpose and Scope
This page details the DeepStream 9.2 build system, orchestration scripts, platform detection logic, artifact retrieval mechanisms, stage-state tracking, system packaging, and the full installation/uninstallation lifecycle. It serves as the primary technical reference for building DeepStream from source across x86 dGPU, NVIDIA Jetson, IGX Thor, and SBSA / DGX Spark platforms [build/BUILD.md:22-31](), [build/build.sh:17-19]().

---

## NVIDIA Compute Stack Prerequisites

Before building DeepStream 9.2 from source, verify that the host or container environment satisfies the required NVIDIA compute stack versions:

| Platform | OS | Driver | CUDA | cuDNN | TensorRT |
|---|---|---|---|---|---|
| x86 dGPU | Ubuntu 24.04 | 595.58.03+ | 13.2 | 9.20.0.48 | 10.16.x | [build/BUILD.md:28-28]() |
| Jetson (aarch64) | JetPack 7.2.1 | — (bundled) | 13.2 | 9.20.0.48 | 10.16.x | [build/BUILD.md:29-29]() |
| IGX Thor (aarch64) | IGX-SW 2.0 GA | — (bundled) | 13.0 | 9.12.0.46 | 10.13.x | [build/BUILD.md:30-30]() |
| SBSA / DGX Spark | Ubuntu 24.04 | 595.58.03+ | 13.2 | 9.20.0.48 | 10.16.x | [build/BUILD.md:31-31]() |

Sources: [build/BUILD.md:26-32]()

---

## Build Architecture & Orchestration (`build/build.sh`)

The build pipeline is orchestrated by `build/build.sh`, which manages platform detection, artifact retrieval, open-source dependency building, plugin/application compilation, and packaging [build/build.sh:17-103]().

### Platform Detection
`build/build.sh` detects the target architecture and environment using `uname -m` and hardware inspection [scripts/install_opensource_deps.sh:73-87](), [scripts/install_artifacts.sh:94-107]():
*   `x86`: Standard x86_64 dGPU systems.
*   `aarch64`: Jetson platforms containing `/etc/nv_tegra_release` [scripts/install_opensource_deps.sh:78-81](), [scripts/install_artifacts.sh:98-101]().
*   `sbsa`: Server Base System Architecture / DGX Spark nodes (bare-metal installation unsupported; executed inside NVIDIA SBSA Docker containers) [build/BUILD.md:104-110](), [scripts/install_opensource_deps.sh:81-83]().

### Build Pipeline and Code Entities
The following diagram links natural language stages to their corresponding orchestration scripts and code entities.

**Build Pipeline and Code Entity Mapping**
```mermaid
graph TD
    subgraph "Entry Point Space"
        A["build/build.sh"] --> B["platform_detection"]
    end

    subgraph "Artifact & Dependency Scripts"
        B -->| "x86 / Jetson" | C["scripts/install_artifacts.sh"]
        A --> D["scripts/install_opensource_deps.sh"]
    end

    subgraph "State Tracking Functions"
        E["stage_is_done()"]
        F["mark_stage_done()"]
        C --> E
        C --> F
        D --> E
        D --> F
    end

    subgraph "Install Destination"
        C --> G["/opt/nvidia/deepstream/deepstream-9.2/"]
        D --> G
    end

    subgraph "State Files"
        G --> H["build/.stage-state"]
        G --> I["build/.stage-state.deps"]
        G --> J["build/.stage-state.artifacts"]
    end
```
Sources: [build/build.sh:21-29](), [scripts/install_opensource_deps.sh:70-111](), [scripts/install_artifacts.sh:78-148]()

---

## Stage-State Tracking & Resumable Builds

DeepStream tracks build progression using state files located in the `build/` directory [build/build.sh:113-122](). This allows interrupted builds to resume without re-running completed stages when `--resume` is passed [build/build.sh:83-83]().

| State File | Target | Description |
|---|---|---|
| `build/.stage-state` | High-level stages | Tracks `artifacts`, `deps`, `gst-utils`, `utils`, `gst-plugins`, `sample_apps`, `tao_apps`, `reference_apps`, `service-maker` [build/build.sh:21-29](), [build/build.sh:114-114]() |
| `build/.stage-state.deps` | Open-source dependencies | Tracks sub-stages such as `deps-opentelemetry`, `deps-civetweb`, `deps-prometheus`, `deps-azure` [build/build.sh:22-22](), [build/build.sh:115-115]() |
| `build/.stage-state.artifacts` | Proprietary artifacts | Tracks individual binary/sample-data package installations [build/build.sh:23-23](), [build/build.sh:116-116]() |

### Key Functions
*   `stage_is_done()`: Validates whether a given stage is marked as `DONE` in the respective state file when `RESUME=1` [build/build.sh:139-142](), [scripts/install_opensource_deps.sh:89-94]()
*   `mark_stage_done()`: Commits a `DONE <name>` record to the stage state file [build/build.sh:149-159](), [scripts/install_opensource_deps.sh:101-111]()

Sources: [build/build.sh:21-29](), [build/build.sh:113-123](), [scripts/install_opensource_deps.sh:89-111]()

---

## Artifact Retrieval & Installation (`scripts/install_artifacts.sh`)

Proprietary runtime binaries and sample data payloads are fetched and installed via `scripts/install_artifacts.sh` [scripts/install_artifacts.sh:17-26]().

### Install Methods (`INSTALL_METHOD=`)
*   **`deb` (Default)**: Downloads prebuilt Debian packages (`deepstream-binaries-<platform>_*.deb` and `deepstream-sample-data_*.deb`) and installs them via `dpkg` [scripts/install_artifacts.sh:20-23](), [scripts/install_artifacts.sh:66-66]().
*   **`tar`**: Downloads and extracts tarballs (`deepstream-binaries-<platform>_<ver>.tar.gz` and `deepstream-sample-data_<ver>.tar.gz`) directly into `/opt/nvidia/deepstream/deepstream-9.2/` [scripts/install_artifacts.sh:24-26](), [scripts/install_artifacts.sh:74-74]().

### Release Asset Resolution
Assets are fetched from GitHub Release tag `9.2.0` (`GITHUB_RELEASE_TAG="9.2.0"`) into `./artifacts/` [scripts/install_artifacts.sh:60-60](). By default, downloaded assets are deleted upon a successful build unless `--keep-assets` is provided [build/build.sh:78-79](), [build/build.sh:108-110]().

Sources: [scripts/install_artifacts.sh:17-86]()

---

## Open-Source Dependencies (`scripts/install_opensource_deps.sh`)

Open-source libraries required by DeepStream are compiled and installed by `scripts/install_opensource_deps.sh` [scripts/install_opensource_deps.sh:17-40]().

*   **`opentelemetry-cpp` (v1.23.0)**: Built with OTLP HTTP and gRPC exporters enabled -> installed to `/opt/nvidia/deepstream/deepstream-9.2/lib` [scripts/install_opensource_deps.sh:21-21](), [scripts/install_opensource_deps.sh:138-153]()
*   **`civetweb` (v1.16)**: Embedded HTTP server library -> `libcivetweb.so` [scripts/install_opensource_deps.sh:22-22]()
*   **`prometheus-cpp` (v1.2.4)**: Metrics core library -> `libprometheus-cpp-core.so` [scripts/install_opensource_deps.sh:23-23]()
*   **`azure-iot-sdk-c` (commit `dbeb521e`)**: Cloud messaging transport -> `libiothub_client.so` [scripts/install_opensource_deps.sh:24-24]()
*   **Headers & SDKs**: Triton Client SDK, Protocol Buffers (`v3.21.12`), `pybind11` (`v2.12.0`), and `dlpack` (`v0.8`) [scripts/install_opensource_deps.sh:28-31]()

Sources: [scripts/install_opensource_deps.sh:17-47]()

---

## Packaging & Distribution (`build/package.sh`)

When `--package` or `--package-format=deb|tar|both` is passed to `build/build.sh`, a successful full build invokes `build/package.sh` [build/build.sh:86-89](), [build/build.sh:130-136](). This bundles the staged installation tree from `/opt/nvidia/deepstream/deepstream-9.2/` into distributable archives (`.deb` or `.tar.gz`) stored under the `build/` directory [AGENTS.md:75-76]().

Sources: [build/build.sh:86-89](), [AGENTS.md:75-76]()

---

## Platform Specifics: SBSA & DGX Spark

SBSA and DGX Spark platforms do not support bare-metal DeepStream installation [build/BUILD.md:106-107](). Execution and building must take place inside the NVIDIA SBSA Docker container [build/BUILD.md:107-109]().

**SBSA Container vs. Host Component Mapping**
```mermaid
graph TD
    subgraph "NVIDIA_SBSA_Docker_Container"
        A["DeepStream Pre-installed (Opt Image)"]
        B["src/gst-plugins/"] -->| "make && make install" | C["/opt/nvidia/deepstream/deepstream-9.2/lib/gst-plugins/"]
    end

    subgraph "Host_Baremetal_Clone"
        D["tools/inference_builder"]
        E["src/apps/reference_apps/deepstream-tracker-3d-multi-view"]
    end
```
Sources: [build/BUILD.md:106-154]()

---

## System Integration, Packaging, & Lifecycle (`install.sh` & `uninstall.sh`)

### System Integration (`scripts/install.sh`)
After compilation, `scripts/install.sh` registers DeepStream binaries and GStreamer plugins using `update-alternatives` with priority calculated from `NVDS_VERSION` [scripts/install.sh:25-32](), [scripts/install.sh:70-92]() and configures dynamic linker paths in `/etc/ld.so.conf.d/deepstream.conf` [scripts/install.sh:77-88]().

### Uninstallation (`scripts/uninstall.sh`)
To remove a DeepStream installation, `scripts/uninstall.sh` unregisters all `update-alternatives` links, cleans up library alternatives, and removes configuration entries [scripts/uninstall.sh:37-101]().

```bash
# Uninstall DeepStream 9.2.0
sudo bash scripts/uninstall.sh 9.2.0
```
Sources: [scripts/install.sh:18-102](), [scripts/uninstall.sh:33-101]()

---

# Page: Docker Containers & Host Provisioning

# Docker Containers & Host Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/package.sh](build/package.sh)
- [deepstream_dockers/README.md](deepstream_dockers/README.md)
- [deepstream_dockers/buildjet.sh](deepstream_dockers/buildjet.sh)
- [deepstream_dockers/buildx86.sh](deepstream_dockers/buildx86.sh)
- [deepstream_dockers/jetson_dockerfiles/Dockerfile_Jetson_Devel](deepstream_dockers/jetson_dockerfiles/Dockerfile_Jetson_Devel)
- [deepstream_dockers/jetson_dockerfiles/Dockerfile_Jetson_Run](deepstream_dockers/jetson_dockerfiles/Dockerfile_Jetson_Run)
- [deepstream_dockers/jetson_specific_files/user_deepstream_python_apps_install.sh](deepstream_dockers/jetson_specific_files/user_deepstream_python_apps_install.sh)
- [deepstream_dockers/sbsa_dockerfiles/Dockerfile_SBSA_Triton](deepstream_dockers/sbsa_dockerfiles/Dockerfile_SBSA_Triton)
- [deepstream_dockers/setup_jetson_build.sh](deepstream_dockers/setup_jetson_build.sh)
- [deepstream_dockers/setup_x86_build.sh](deepstream_dockers/setup_x86_build.sh)
- [deepstream_dockers/x86_64_specific_files/user_deepstream_python_apps_install.sh](deepstream_dockers/x86_64_specific_files/user_deepstream_python_apps_install.sh)
- [deepstream_dockers/x86_dockerfiles/Dockerfile_samples_x86](deepstream_dockers/x86_dockerfiles/Dockerfile_samples_x86)
- [deepstream_dockers/x86_dockerfiles/Dockerfile_triton_x86](deepstream_dockers/x86_dockerfiles/Dockerfile_triton_x86)
- [src/apps/reference_apps/deepstream-masktracker/README.md](src/apps/reference_apps/deepstream-masktracker/README.md)
- [src/apps/reference_apps/deepstream-tracker-3d/README.md](src/apps/reference_apps/deepstream-tracker-3d/README.md)
- [src/apps/sample_apps/TritonBackendEnsemble/README](src/apps/sample_apps/TritonBackendEnsemble/README)
- [src/apps/sample_apps/TritonOnnxYolo/README](src/apps/sample_apps/TritonOnnxYolo/README)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion)
- [src/apps/sample_apps/deepstream-lidar-inference-app/README](src/apps/sample_apps/deepstream-lidar-inference-app/README)

</details>



This page details the architecture, build pipelines, and runtime configurations for NVIDIA DeepStream 9.2 Docker containers across x86 dGPU, NVIDIA Jetson, and Server Base System Architecture (SBSA) platforms, along with host provisioning and cross-compilation mechanisms.

## Docker Deployment Strategy & Image Variants

DeepStream provides containerized environments hosted via NVIDIA NGC and custom-built Dockerfiles supporting Ubuntu 24.04, CUDA 13.2, TensorRT 10.16, and Python 3.12 [deepstream_dockers/x86_dockerfiles/Dockerfile_samples_x86:16-25](), [deepstream_dockers/x86_dockerfiles/Dockerfile_triton_x86:17-22]().

### Image Variants
*   **Development & Triton Images (`Dockerfile_triton_x86`, `Dockerfile_Jetson_Devel`, `Dockerfile_SBSA_Triton`)**: Built on NVIDIA Triton Inference Server containers (`nvcr.io/nvidia/tritonserver:26.03-py3` or `26.04-py3`). These include development headers, CMake, protobuf compilers, OpenTelemetry v1.23.0, and the Triton Client SDK [deepstream_dockers/x86_dockerfiles/Dockerfile_triton_x86:17-22](), [deepstream_dockers/jetson_dockerfiles/Dockerfile_Jetson_Devel:21-26](), [deepstream_dockers/sbsa_dockerfiles/Dockerfile_SBSA_Triton:25-32]().
*   **Runtime & Samples Images (`Dockerfile_samples_x86`, `Dockerfile_Jetson_Run`)**: Built on CUDA runtime base images (`nvcr.io/nvidia/cuda:13.2.0-runtime-ubuntu24.04`), containing optimized GStreamer pipelines, TensorRT runtime libraries, and sample dependencies [deepstream_dockers/x86_dockerfiles/Dockerfile_samples_x86:16-25](), [deepstream_dockers/jetson_dockerfiles/Dockerfile_Jetson_Run:19-25]().

### Platform Execution Matrix

| Platform | Base Image / Runtime | Key Container Requirements |
| :--- | :--- | :--- |
| **x86 (dGPU)** | `nvcr.io/nvidia/cuda:13.2.0-runtime-ubuntu24.04` | `--runtime=nvidia`, GLX / EGL bind mounts (`10_nvidia.json`) [deepstream_dockers/x86_dockerfiles/Dockerfile_samples_x86:16-18](), [deepstream_dockers/x86_dockerfiles/Dockerfile_triton_x86:139-140]() |
| **Jetson (aarch64)** | `nvcr.io/nvidia/tritonserver:26.04-py3` / L4T BSP | Jetson external APT repositories (`repo.download.nvidia.com/jetson`), Tegra multimedia runtime mounts [deepstream_dockers/jetson_dockerfiles/Dockerfile_Jetson_Devel:21-34]() |
| **SBSA (ARM dGPU)** | `--platform=linux/arm64` Triton SDK/Runtime | Baked Tegra multimedia stack extracted via `extract_packages.sh` from Jetson Linux BSP (`Jetson_Linux_R*_aarch64.tbz2`), `--privileged` execution [deepstream_dockers/sbsa_dockerfiles/Dockerfile_SBSA_Triton:30-78]() |

### Code Entity to Container Build Flow

```mermaid
graph TD
    subgraph "Build_Scripts_Space"
        buildx86_sh["buildx86.sh"] -- "Invokes Docker build" --> Dockerfile_triton_x86["Dockerfile_triton_x86"]
        buildjet_sh["buildjet.sh"] -- "Invokes --platform linux/arm64" --> Dockerfile_Jetson_Devel["Dockerfile_Jetson_Devel"]
        setup_sbsa_sh["setup_sbsa_build.sh"] -- "Stages BSP tarball" --> Dockerfile_SBSA_Triton["Dockerfile_SBSA_Triton"]
    end

    subgraph "Docker_Image_Layers"
        Dockerfile_triton_x86 -- "Installs DS SDK" --> DS_Triton_x86_Image["DS_Triton_x86_Image"]
        Dockerfile_Jetson_Devel -- "Fetches Jetson BSP & PyDS" --> DS_Jetson_Devel_Image["DS_Jetson_Devel_Image"]
        Dockerfile_SBSA_Triton -- "Extracts Tegra stack" --> DS_SBSA_Triton_Image["DS_SBSA_Triton_Image"]
    end
```
Sources: [deepstream_dockers/x86_dockerfiles/Dockerfile_triton_x86:1-193](), [deepstream_dockers/jetson_dockerfiles/Dockerfile_Jetson_Devel:1-174](), [deepstream_dockers/sbsa_dockerfiles/Dockerfile_SBSA_Triton:1-186](), [deepstream_dockers/README.md:1-50]()

---

## Cross-Platform Compilation & Build Setup

The container build infrastructure uses helper setup scripts (`setup_x86_build.sh`, `setup_jetson_build.sh`) to stage dependencies, GStreamer plugins (`libgstrtpmanager.so`, `libgstrtsp.so`, `libgstvideoparsersbad.so`), and entrypoint scripts into the Docker build context [deepstream_dockers/README.md:36-67]().

### SBSA & Jetson BSP Package Handling
Unlike x86 dGPU containers, SBSA and Jetson environments rely on Tegra libraries. On SBSA hosts (such as GB200, Grace, or DGX Spark), containers package the multimedia stack by extracting the Jetson Linux Driver Package (BSP) directly inside `Dockerfile_SBSA_Triton` using `extract_packages.sh` [deepstream_dockers/sbsa_dockerfiles/Dockerfile_SBSA_Triton:63-78]():

```mermaid
graph LR
    subgraph "Host_Context"
        setup_sbsa_build["setup_sbsa_build.sh"] -- "Stages BSP" --> Jetson_Linux_BSP_Tarball["Jetson_Linux_R*_aarch64.tbz2"]
    end

    subgraph "Dockerfile_SBSA_Triton_Execution"
        Jetson_Linux_BSP_Tarball -- "--mount=type=bind" --> extract_packages_sh["extract_packages.sh"]
        extract_packages_sh -- "Unpacks multimedia stack" --> SBSA_Container_Root["SBSA_Container_Root"]
    end
```
Sources: [deepstream_dockers/setup_x86_build.sh:1-49](), [deepstream_dockers/setup_jetson_build.sh:1-39](), [deepstream_dockers/sbsa_dockerfiles/Dockerfile_SBSA_Triton:63-79]()

---

## Python Bindings & PyDS Installation Scripts

DeepStream Docker images support Python bindings (`PyDS`) via automated installer scripts (`user_deepstream_python_apps_install.sh`) located in platform-specific directories [deepstream_dockers/x86_64_specific_files/user_deepstream_python_apps_install.sh:18-27](), [deepstream_dockers/jetson_specific_files/user_deepstream_python_apps_install.sh:18-27]().

### Installation Modes
1.  **Wheel Download (`-v <version>`)**: Automatically pulls precompiled Python wheels (`pyds-$version-cp312-cp312-linux_x86_64.whl` or `linux_aarch64.whl`) from GitHub releases and installs them via `pip3 install` [deepstream_dockers/x86_64_specific_files/user_deepstream_python_apps_install.sh:115-151]().
2.  **Source Build (`-b` / `--build-bindings`)**: Clones `https://github.com/NVIDIA-AI-IOT/deepstream_python_apps`, sets up a virtual environment, configures `gst-python` subprojects via `meson` and `ninja`, and builds the bindings package using `python3 -m build` [deepstream_dockers/x86_64_specific_files/user_deepstream_python_apps_install.sh:80-114]().

### Python Build Data Flow

```mermaid
graph TD
    subgraph "Execution_Parameters"
        user_deepstream_python_apps_install_sh["user_deepstream_python_apps_install.sh"] -- "-v version" --> Download_Wheel["Download Precompiled Wheel"]
        user_deepstream_python_apps_install_sh -- "-b build-bindings" --> Clone_Repository["Clone deepstream_python_apps"]
    end

    subgraph "Build_Process"
        Clone_Repository -- "Submodule init" --> Meson_Build_Gst_Python["Meson Build gst-python"]
        Meson_Build_Gst_Python -- "Ninja install" --> Python_Build_Module["Python Build Module"]
        Python_Build_Module -- "Emit wheel" --> Pip_Install_Whl["pip3 install pyds wheel"]
    end
```
Sources: [deepstream_dockers/x86_64_specific_files/user_deepstream_python_apps_install.sh:58-114](), [deepstream_dockers/jetson_specific_files/user_deepstream_python_apps_install.sh:1-129]()

---

## Host Provisioning & Environment Configuration

Host provisioning for DeepStream involves configuring the NVIDIA Container Toolkit, ensuring appropriate NVIDIA driver versions, setting up CUDA keyrings (`cuda-keyring`), and handling user additional installation scripts (`user_additional_install.sh`) inside containers to provision audio/video codecs, RTSP modules, and developer tools [deepstream_dockers/README.md:16-24](), [deepstream_dockers/README.md:130-136]().

*   **Additional Runtime Libraries**: Since DeepStream 6.3, containers do not package libraries for audio parsing, CPU decode, and CPU encode by default [deepstream_dockers/README.md:16-19](). Executing `/opt/nvidia/deepstream/deepstream/user_additional_install.sh` inside the container resolves these runtime dependencies [deepstream_dockers/README.md:20-24]().
*   **Triton Sample Requirements**: Additional multimedia codecs (such as `libflac8`, `libmp3lame0`, `libxvidcore4`, and `ffmpeg`) must be installed on the host or container when executing Triton classification/detection workflows [deepstream_dockers/README.md:26-33]().

Sources: [deepstream_dockers/README.md:1-165]()

---

# Page: Open-Source Dependencies

# Open-Source Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepstream_dockers/x86_64_specific_files/deps/gRPC_installation.sh](deepstream_dockers/x86_64_specific_files/deps/gRPC_installation.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install_artifacts.sh](scripts/install_artifacts.sh)
- [scripts/install_opensource_deps.sh](scripts/install_opensource_deps.sh)
- [scripts/prepare_ds_triton_model_repo.sh](scripts/prepare_ds_triton_model_repo.sh)
- [scripts/prepare_ds_triton_tao_model_repo.sh](scripts/prepare_ds_triton_tao_model_repo.sh)
- [scripts/triton_backend_setup.sh](scripts/triton_backend_setup.sh)
- [scripts/uninstall.sh](scripts/uninstall.sh)
- [skills/deepstream-sop/references/license.txt](skills/deepstream-sop/references/license.txt)
- [src/gst-plugins/gst-nvdsvideotemplate/customlib_impl/Makefile](src/gst-plugins/gst-nvdsvideotemplate/customlib_impl/Makefile)

</details>



This page provides technical details on the open-source libraries, compilers, and SDKs that NVIDIA DeepStream 9.2 relies on for telemetry, web services, cloud connectivity, inference, and Python/tensor interoperability. These dependencies are managed and installed via the `scripts/install_opensource_deps.sh` script, which automates fetching, building, and installing shared libraries and headers into the DeepStream SDK and opt paths [scripts/install_opensource_deps.sh:17-18]().

## Dependency Management Overview

The installation script uses a stage-state tracking mechanism to ensure idempotency. It records successfully completed installation stages in a state file located at `build/.stage-state.deps` [scripts/install_opensource_deps.sh:53](). This allows the build system (`build/build.sh`) to skip already-installed components when `RESUME=1` is passed [scripts/install_opensource_deps.sh:51]().

### Core Build and Installation Catalog
The script targets specific versions of libraries to guarantee binary and API compatibility with DeepStream GStreamer plugins, utility libraries, and Python bindings.

| Library | Version / Commit | Purpose | Target Install Location / Files |
| :--- | :--- | :--- | :--- |
| **OpenTelemetry C++** | v1.23.0 | Observability, Tracing & Metrics Export | `libopentelemetry_*.so` (HTTP + gRPC) [scripts/install_opensource_deps.sh:21]() |
| **Civetweb** | v1.16 | Embedded HTTP Server | `libcivetweb.so` [scripts/install_opensource_deps.sh:22]() |
| **Prometheus C++** | v1.2.4 | Metrics Collection & Exposition | `libprometheus-cpp-core.so` [scripts/install_opensource_deps.sh:23]() |
| **Azure IoT SDK C** | commit `dbeb521e` (v1.11.0) | Cloud IoT Hub Connectivity | `libiothub_client.so` [scripts/install_opensource_deps.sh:24]() |
| **Protobuf Compiler** | v3.21.12 | Serialization & Schema Compilation | `/opt/proto` [scripts/install_opensource_deps.sh:29]() |
| **Triton Client SDK** | x86: v2.67.0 / aarch64: v2.68.0 | Inference Server Communications | `/opt/tritonclient` [scripts/install_opensource_deps.sh:28]() |
| **pybind11** | v2.12.0 | C++/Python Binding Generation | `/opt/pybind11` [scripts/install_opensource_deps.sh:30]() |
| **dlpack** | v0.8 | Tensor Memory Interoperability | `/opt/dlpack` [scripts/install_opensource_deps.sh:31]() |
| **half** | v2.1.0 | Half-precision Floating Point Math | `/opt/half` [scripts/install_opensource_deps.sh:27]() |

Sources: [scripts/install_opensource_deps.sh:21-31]()

---

## Observability & Web Stack

DeepStream integrates a modern observability stack for real-time monitoring of pipeline performance, tracking frame rates, inference latencies, and exporter metrics.

### OpenTelemetry (OTLP)
The `opentelemetry-cpp` library is compiled with support for both **HTTP** and **gRPC** exporters [scripts/install_opensource_deps.sh:144-145](). It is integrated with DeepStream's telemetry layer to push spans and metrics to collectors such as `deepstream-otelcol`.

### Civetweb & Prometheus
`civetweb` provides the underlying HTTP server functionality required for REST APIs and metrics endpoints [scripts/install_opensource_deps.sh:22](). `prometheus-cpp` builds on top of this to expose a `/metrics` endpoint for scraping [scripts/install_opensource_deps.sh:23]().

### Diagram: Observability Stack Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["TelemetryCollection"]
        B["MetricsEndpoint"]
        C["HTTPServer"]
    end

    subgraph "CodeEntitySpace"
        D["libopentelemetry_exporter_otlp_http_metric.so"]
        E["libprometheus-cpp-core.so"]
        F["libcivetweb.so"]
        G["scripts/install_opensource_deps.sh"]
    end

    G -->|compiles| D
    G -->|compiles| E
    G -->|compiles| F
    D -.->|exportsTo| A
    E -.->|provides| B
    F -.->|underlies| B
```
Sources: [scripts/install_opensource_deps.sh:21-23](), [scripts/install_opensource_deps.sh:138-168]()

---

## Cloud Connectivity & Messaging

DeepStream utilizes protocol adaptors to communicate with cloud platforms and message brokers.

### Azure IoT Hub & Protocol Buffers
The script checks out and builds `azure-iot-sdk-c` to produce `libiothub_client.so` [scripts/install_opensource_deps.sh:24](). Additionally, the Protocol Buffers compiler (`protoc`) version 3.21.12 is installed to `/opt/proto` [scripts/install_opensource_deps.sh:29](). It compiles `.proto` schema definitions into C++ classes utilized by serialization adaptors and schema management modules.

### Diagram: Protocol Adaptor Compilation and Serialization
```mermaid
graph LR
    subgraph "BuildSystem"
        PROTOC["/opt/proto/bin/protoc"]
        SCHEMA["schema.proto"]
        MK["kafka_protocol_adaptor/Makefile"]
    end

    subgraph "Libraries"
        LPROTO["libprotobuf.so"]
        LKAFKA["libnvds_kafka_proto.so"]
        LRD["librdkafka.so"]
    end

    SCHEMA -->|input| PROTOC
    PROTOC -->|generates| CC["schema.pb.cc"]
    CC -->|compiledInto| LKAFKA
    MK -->|links| LPROTO
    MK -->|links| LRD
    MK -->|outputs| LKAFKA
```
Sources: [scripts/install_opensource_deps.sh:24](), [scripts/install_opensource_deps.sh:29]()

---

## Triton Inference Server Integration

For complex, multi-model inference pipelines using the `nvinferserver` plugin, DeepStream depends on the **Triton Client SDK** [scripts/install_opensource_deps.sh:28]().

*   **Installation Path:** Installed as a zip archive under `/opt/tritonclient` [scripts/install_opensource_deps.sh:28]().
*   **Runtime Libraries:** Components such as `libgrpcclient.so` are copied into DeepStream's library search path [scripts/triton_backend_setup.sh:136-153]() to facilitate gRPC communication with Triton servers.

Sources: [scripts/install_opensource_deps.sh:28](), [scripts/triton_backend_setup.sh:136-153]()

---

## Python Bindings & Tensor Interoperability

DeepStream 9.2 incorporates Python modules and zero-copy tensor interoperability libraries, which are fetched and provisioned via `install_opensource_deps.sh`.

### pybind11 & dlpack
*   **pybind11 (v2.12.0):** Installed as header-only libraries to `/opt/pybind11` [scripts/install_opensource_deps.sh:30](). It enables the generation of Python bindings for DeepStream pipeline components, Service Maker, and custom inference parsers.
*   **dlpack (v0.8):** Installed to `/opt/dlpack` [scripts/install_opensource_deps.sh:31](). It provides a standard hardware-agnostic tensor structure representation (`DLManagedTensor`), allowing zero-copy sharing of GPU memory buffers between DeepStream `NvBufSurface` handles and PyTorch/CUDA frameworks.

### Diagram: Interoperability Libraries to Code Spaces
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PythonBindings"]
        B["ZeroCopyTensorSharing"]
        C["HalfPrecisionMath"]
    end

    subgraph "CodeEntitySpace"
        D["/opt/pybind11"]
        E["/opt/dlpack"]
        F["/opt/half"]
        G["scripts/install_opensource_deps.sh"]
    end

    G -->|provisions| D
    G -->|provisions| E
    G -->|provisions| F
    D -.->|powers| A
    E -.->|powers| B
    F -.->|powers| C
```
Sources: [scripts/install_opensource_deps.sh:27](), [scripts/install_opensource_deps.sh:30-31]()

---

## Infrastructure Dependencies

The installation script also provisions core system-level libraries via `apt` and external repositories:

*   **Messaging Drivers:** `librdkafka`, `libmosquitto`, `librabbitmq`, and `hiredis` [scripts/install_opensource_deps.sh:34-38]().
*   **Graphics & Parsing:** `libpango`, `libcairo`, `libjson-glib`, `libharfbuzz-dev`, `nlohmann-json3-dev`, and `libboost-dev` [scripts/install_opensource_deps.sh:34-36]().
*   **Networking:** `openucx` (`libucx-dev`) for high-performance RDMA transport [scripts/install_opensource_deps.sh:37]().

Sources: [scripts/install_opensource_deps.sh:32-38]()

---

# Page: Documentation Site & Cloud Launchables

# Documentation Site & Cloud Launchables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/fern/README.md](docs/fern/README.md)
- [docs/fern/docs.yml](docs/fern/docs.yml)
- [docs/fern/versions/9.2.yml](docs/fern/versions/9.2.yml)
- [docs/fern/versions/archives.yml](docs/fern/versions/archives.yml)
- [docs/index.mdx](docs/index.mdx)
- [docs/text/DS_API_Guide.mdx](docs/text/DS_API_Guide.mdx)
- [docs/text/DS_Archives.mdx](docs/text/DS_Archives.mdx)
- [docs/text/DS_C_Sample_Apps.mdx](docs/text/DS_C_Sample_Apps.mdx)
- [docs/text/DS_Libraries.mdx](docs/text/DS_Libraries.mdx)
- [docs/text/DS_Python_Sample_Apps.mdx](docs/text/DS_Python_Sample_Apps.mdx)
- [docs/text/DS_Quickstart.mdx](docs/text/DS_Quickstart.mdx)
- [docs/text/DS_Release_notes.mdx](docs/text/DS_Release_notes.mdx)
- [docs/text/DS_WSL2_FAQ.mdx](docs/text/DS_WSL2_FAQ.mdx)
- [docs/text/DS_on_WSL2.mdx](docs/text/DS_on_WSL2.mdx)
- [docs/text/DS_plugin_gst-nvstreammux2.mdx](docs/text/DS_plugin_gst-nvstreammux2.mdx)
- [docs/text/DS_ref_app_github.mdx](docs/text/DS_ref_app_github.mdx)
- [docs/text/DS_sample_configs_streams.mdx](docs/text/DS_sample_configs_streams.mdx)
- [docs/text/DS_service_maker_python.mdx](docs/text/DS_service_maker_python.mdx)
- [docs/text/DS_troubleshooting.mdx](docs/text/DS_troubleshooting.mdx)

</details>



## Purpose and Scope
This section details the architecture, configuration, and versioning mechanisms of the NVIDIA DeepStream documentation site, which is built using the Fern framework and located under the `docs/` and `docs/fern/` directories [docs/fern/README.md:4-11](). Additionally, it covers cloud launchable deployment workflows and hosted GPU environments designed to spin up DeepStream SDK instances using containerized runtime images distributed via the GitHub Container Registry (`ghcr.io/nvidia/deepstream`) [docs/text/DS_Release_notes.mdx:46-48]().

Sources: [docs/fern/README.md:4-11](), [docs/fern/docs.yml:4-31](), [docs/text/DS_Release_notes.mdx:43-48]()

---

## Fern Documentation Structure & Configuration
The DeepStream documentation repository is organized into raw authoring content and site compilation configurations. Markdown and MDX files reside in `docs/`, while build configurations, branding settings, and version manifests are centralized under `docs/fern/` [docs/fern/README.md:8-11]().

The primary configuration file is `docs/fern/docs.yml`, which defines global site metadata, custom domains (`docs.nvidia.com/deepstream`), global themes (`nvidia`), and navigation routing [docs/fern/docs.yml:4-24]().

```mermaid
graph TD
    A["docs/fern/docs.yml"] -->|Defines| B["GlobalTheme: nvidia"]
    A -->|Configures| C["CustomDomain: docs.nvidia.com/deepstream"]
    A -->|Maps Versions| D["versions/9.2.yml"]
    A -->|Maps Archives| E["versions/archives.yml"]
    F["docs/index.mdx"] -->|Acts As| G["RootLandingPage"]
    
    subgraph "Code Entity Space"
        A
        D
        E
        F
    end

    subgraph "Natural Language Space"
        B
        C
        G
    end
```
*Diagram 1: Fern Site Configuration and Root Structure Mapping linking authoring files (`docs/fern/docs.yml`, `docs/index.mdx`) to site properties.*

Sources: [docs/fern/docs.yml:1-31](), [docs/index.mdx:1-29](), [docs/fern/README.md:4-11]()

---

## Local Preview and Validation Pipeline
Developers can build, validate, and preview the documentation locally before publishing to production. The toolchain relies on the `fern-api` npm package configured within the documentation environment.

1. **Local Development Server**: Spin up a local hot-reloading preview server using `npx fern docs dev` from the `docs/fern/` directory [docs/fern/README.md:13-18]().
2. **Schema and Link Validation**: Run `npx fern check` to verify MDX syntax, frontmatter properties, and cross-reference slug validity across all version manifests [docs/fern/README.md:20-24]().

Sources: [docs/fern/README.md:13-24]()

---

## Versioning Model and Navigation Trees
DeepStream documentation supports multi-version publishing. The version index is declared in `docs/fern/docs.yml` under the `versions` key, mapping display names to individual version YAML files (e.g., `versions/9.2.yml` and `versions/archives.yml`) [docs/fern/docs.yml:25-31]().

Each version file defines a hierarchical navigation tree that links sections to target MDX files and URL slugs [docs/fern/versions/9.2.yml:4-165](). For example, the root landing page is mapped directly via `docs/index.mdx`, while plugin guides and sample apps are organized into categorical sections [docs/fern/versions/9.2.yml:4-15]().

Sources: [docs/fern/docs.yml:25-31](), [docs/fern/versions/9.2.yml:4-165]()

---

## Cloud Launchables & Hosted GPU Environments
To facilitate rapid evaluation without local hardware constraints, DeepStream provides cloud launchable configurations and notebook integrations (such as Brev and cloud container templates). These environments automate the provisioning of hosted NVIDIA GPUs, driver installations, and container runtimes pulling from the unified container registry [docs/text/DS_Release_notes.mdx:46-48]().

```mermaid
graph TD
    A["BrevCloudLaunchable"] -->|Provisions| B["HostedNvidiaGPU"]
    B -->|RunsContainer| C["ghcr.io/nvidia/deepstream:9.2-triton-multiarch"]
    C -->|Executes| D["deepstream-app"]
    C -->|Mounts| E["samples/configs/deepstream-app"]
    
    subgraph "Code Entity Space"
        C
        D
        E
    end

    subgraph "Natural Language Space"
        A
        B
    end
```
*Diagram 2: Cloud Launchable Execution Flow mapping cloud environments to container images (`ghcr.io/nvidia/deepstream`), runtime executables (`deepstream-app`), and configuration mounts (`samples/configs/deepstream-app`).*

When launching DeepStream in hosted cloud environments, container startup commands bind necessary device capabilities and runtime libraries to ensure hardware-accelerated decoding, inference, and display rendering work seamlessly across cloud instances [docs/text/DS_Release_notes.mdx:46-48]().

Sources: [docs/text/DS_Release_notes.mdx:43-48](), [docs/text/DS_sample_configs_streams.mdx:11-45]()

---

# Page: Core Pipeline Architecture

# Core Pipeline Architecture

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



## Purpose and Scope

This page provides a high-level architectural overview of the GStreamer-based NVIDIA DeepStream pipeline. It outlines how video and sensor streams are ingested, batched, processed via hardware-accelerated inference and tracking plugins, decorated with on-screen display (OSD) metadata, and routed to sinks or cloud brokers. 

DeepStream relies heavily on zero-copy hardware memory management (`memory:NVMM`) and unified metadata structures (`NvDsBatchMeta`) across its plugin and utility library layers [includes/gst-nvcommon.h:35-117](), [docs/text/DS_Overview.mdx:33-48](). 

This is a parent page. For deep technical details, implementation specifics, and configuration guides, refer to the following child pages:
- [GStreamer Plugins](#2.1) — Catalog of plugins in `src/gst-plugins/`.
- [Inference Engine Layer](#2.2) — `nvinfer`, `nvinferserver`, and the `NvDsInferContext` API.
- [Multi-Object Tracking](#2.3) — `nvtracker` and `nvmultiobjecttracker` algorithms.
- [Metadata Muxing & Parallel Inference](#2.4) — `nvdsmetamux` and branched pipelines.
- [Metadata Serialization & Utilities](#2.5) — `gst-nvdsmetautils` and IPC/UCX transport [src/README.md:28-88]().

Sources: [src/README.md:28-88](), [docs/text/DS_Overview.mdx:33-48](), [includes/gst-nvcommon.h:35-117]()

---

## Pipeline Data Flow & Architecture

The DeepStream pipeline processes streaming data through a series of specialized GStreamer elements and hardware-accelerated backend libraries. Data flows from sources into a stream multiplexer, batches frames for GPU-accelerated inference and tracking, enriches metadata, and outputs results via rendering sinks or messaging brokers [docs/text/DS_Overview.mdx:33-48]().

### Diagram: Pipeline High-Level Architecture to Code Entities
This diagram bridges natural language architecture concepts to concrete source code entities and library files.

```mermaid
graph LR
    subgraph "Input Layer"
        SRC[""nvurisrcbin""]
    end

    subgraph "Processing Layer"
        MUX[""GstNvStreamMux<br/>gstnvstreammux.cpp""]
        INF[""GstNvInfer<br/>gstnvinfer.cpp""]
        TRK[""GstNvTracker<br/>nvtracker""]
    end

    subgraph "Output Layer"
        OSD[""GstNvDsOSD<br/>libnvll_osd.so""]
        BROKER[""GstNvMsgBroker<br/>gstnvmsgbroker.cpp""]
    end

    SRC --> MUX
    MUX --> INF
    INF --> TRK
    TRK --> OSD
    OSD --> BROKER

    %% Code Entity Mapping
    INF -.-> |uses API| libTRT[""libnvds_infer.so""]
    MUX -.-> |uses library| libMux[""libnvdsgst_helper.so""]
    BROKER -.-> |uses protocol api| libMsg[""nvds_msgapi.h""]
```
Sources: [docs/text/DS_Overview.mdx:33-48](), [src/README.md:28-76]()

---

## Core Subsystems Overview

### 2.1. GStreamer Plugins

DeepStream provides a rich set of open-source and proprietary GStreamer plugins located in `src/gst-plugins/` [src/README.md:64-68](). These plugins wrap hardware-accelerated functionalities such as stream muxing (`nvstreammux`, `nvmultiurisrcbin`, `nvdynamicsrcbin`), AI inference (`nvinfer`, `nvinferserver`), multi-object tracking (`nvtracker`), analytics (`nvdsanalytics`), and on-screen display (`nvdsosd`).

For details, see [GStreamer Plugins](#2.1).

Sources: [src/README.md:64-68](), [docs/text/DS_Overview.mdx:39-48]()

---

### 2.2. Inference Engine Layer

The inference subsystem supports native TensorRT execution via `nvinfer` [src/README.md:78]() and multi-framework model serving via Triton Inference Server through `nvinferserver` [src/README.md:107](). Both plugins are backed by helper utility libraries like `libnvds_infer.so` and expose programmatic interfaces via the `NvDsInferContext` API.

For details, see [Inference Engine Layer](#2.2).

Sources: [src/README.md:78](), [src/README.md:107]()

---

### 2.3. Multi-Object Tracking

Object tracking is handled by the `nvtracker` GStreamer plugin interacting with the `nvmultiobjecttracker` library. It supports multiple tracking algorithms including NvDCF, DeepSORT, IOU, NvSORT, and MaskTracker, configurable via YAML parameter files alongside ReID model integrations.

For details, see [Multi-Object Tracking](#2.3).

Sources: [docs/text/DS_Accuracy.mdx:5-17](), [src/README.md:83-88]()

---

### 2.4. Metadata Muxing & Parallel Inference

Complex pipelines often branch to run parallel analytics or secondary inference models. The `nvdsmetamux` plugin handles metadata merging and PTS synchronization across parallel branches, ensuring that disparate analytical results are correctly synchronized back into the primary stream batch metadata (`NvDsBatchMeta`).

For details, see [Metadata Muxing & Parallel Inference](#2.4).

Sources: [docs/text/DS_Overview.mdx:75](), [src/README.md:78-80]()

---

### 2.5. Metadata Serialization & Utilities

The `gst-nvdsmetautils` library package provides capabilities for serializing video/audio metadata and SEI (Supplemental Enhancement Information) payloads. Additionally, `nvdsmetainsert` and `nvdsmetaextract` facilitate high-performance IPC and UCX buffer/metadata sharing across process boundaries.

For details, see [Metadata Serialization & Utilities](#2.5).

Sources: [src/README.md:70-88]()

---

## Subsystem Code Entity Mapping

The following diagram associates deep-level GStreamer plugin elements with their implementing source files and runtime utility libraries.

```mermaid
graph TD
    subgraph "GStreamer Element Layer"
        GstInfer[""GstNvInfer<br/>(gstnvinfer.cpp)""]
        GstMux[""GstNvStreamMux<br/>(gstnvstreammux.cpp)""]
        GstBroker[""GstNvMsgBroker<br/>(gstnvmsgbroker.cpp)""]
    end

    subgraph "Utility Library Layer"
        libInfer[""libnvds_infer.so""]
        libMuxHelper[""libnvdsgst_helper.so""]
        libMsgApi[""libnvds_msgbroker.so""]
    end

    GstInfer --> libInfer
    GstMux --> libMuxHelper
    GstBroker --> libMsgApi
```
Sources: [src/README.md:64-88](), [src/gst-plugins/README.md]()

---

## Memory Management

DeepStream pipelines maintain high throughput by keeping video frames in hardware-accelerated memory (`memory:NVMM`) throughout execution. This avoids costly CPU-GPU memory copies [includes/gst-nvcommon.h:35-65](). The `NvBufSurface` structure serves as the primary multi-buffer container passed across elements, holding pointers to GPU device memory (on x86 dGPU) or Surface Arrays (on Jetson platforms) [includes/gst-nvcommon.h:111]().

Sources: [includes/gst-nvcommon.h:35-117](), [docs/text/DS_Overview.mdx:35]()

---

# Page: GStreamer Plugins

# GStreamer Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/text/DS_3D_Depth_Camera.mdx](docs/text/DS_3D_Depth_Camera.mdx)
- [docs/text/DS_3D_Lidar_Inference.mdx](docs/text/DS_3D_Lidar_Inference.mdx)
- [docs/text/DS_AutoMagicCalib.mdx](docs/text/DS_AutoMagicCalib.mdx)
- [docs/text/DS_Inference_Builder.mdx](docs/text/DS_Inference_Builder.mdx)
- [docs/text/DS_RestServer.mdx](docs/text/DS_RestServer.mdx)
- [docs/text/DS_plugin_gst-nvdewarper.mdx](docs/text/DS_plugin_gst-nvdewarper.mdx)
- [docs/text/DS_plugin_gst-nvdsmetamux.mdx](docs/text/DS_plugin_gst-nvdsmetamux.mdx)
- [docs/text/DS_plugin_gst-nvmultiurisrcbin.mdx](docs/text/DS_plugin_gst-nvmultiurisrcbin.mdx)
- [src/apps/sample_apps/deepstream-server/README](src/apps/sample_apps/deepstream-server/README)
- [src/apps/sample_apps/deepstream-test4/README](src/apps/sample_apps/deepstream-test4/README)
- [src/apps/sample_apps/deepstream-test5/README](src/apps/sample_apps/deepstream-test5/README)
- [src/gst-plugins/gst-dsexample-cuda/README](src/gst-plugins/gst-dsexample-cuda/README)
- [src/gst-plugins/gst-dsexample/README](src/gst-plugins/gst-dsexample/README)
- [src/gst-plugins/gst-nvdstextembedder/README.md](src/gst-plugins/gst-nvdstextembedder/README.md)
- [src/gst-plugins/gst-nvdsudp/README](src/gst-plugins/gst-nvdsudp/README)
- [src/gst-plugins/gst-nvdsvisionencoder-c/README.md](src/gst-plugins/gst-nvdsvisionencoder-c/README.md)
- [src/gst-plugins/gst-nvinfer/README](src/gst-plugins/gst-nvinfer/README)
- [src/gst-plugins/gst-nvmultistream2/Makefile](src/gst-plugins/gst-nvmultistream2/Makefile)
- [src/gst-plugins/gst-nvmultistream2/gstnvmultistream.cpp](src/gst-plugins/gst-nvmultistream2/gstnvmultistream.cpp)
- [src/service-maker/sources/apps/cpp/deepstream_3d_action_recognition_app/README](src/service-maker/sources/apps/cpp/deepstream_3d_action_recognition_app/README)
- [src/service-maker/sources/apps/cpp/deepstream_sr_test_app/README](src/service-maker/sources/apps/cpp/deepstream_sr_test_app/README)
- [src/service-maker/sources/apps/cpp/deepstream_test4_app/README](src/service-maker/sources/apps/cpp/deepstream_test4_app/README)
- [src/service-maker/sources/apps/python/flow_api/deepstream_3d_action_recognition_app/README](src/service-maker/sources/apps/python/flow_api/deepstream_3d_action_recognition_app/README)

</details>



This page provides a technical catalog and architectural overview of the GStreamer plugins located in `src/gst-plugins/`. These plugins form the core building blocks of DeepStream's accelerated video, inference, tracking, analytics, and messaging pipelines.

## Overview

DeepStream GStreamer plugins leverage NVIDIA hardware accelerators (NVDEC, NVENC, GPU, DLA) to perform high-throughput stream multiplexing, deep learning inference, object tracking, spatial analytics, and on-screen display (OSD). These plugins communicate via standardized `NvDsBatchMeta` and `NvDsFrameMeta` data structures attached to `GstBuffer` objects.

**Sources:** [src/gst-plugins/README.md](), [src/README.md:58-62]()

---

## Stream Multiplexing and Source Management

### nvstreammux and nvstreammux2
The `nvstreammux` plugin batches frames from multiple input sources into a single batched buffer for downstream inference and processing. 

* **Implementation:** The SDK utilizes an advanced batching implementation (often referred to as `nvstreammux2`), which can be selected or controlled via environment flags such as `USE_NEW_NVSTREAMMUX=yes` [src/gst-plugins/gst-nvmultistream2/gstnvmultistream.cpp:38-40]().
* **Key Logic:** It manages frame queueing, batching timeouts (`batched-push-timeout`), and memory transformations (`NvBufSurface`) across heterogeneous sources.
* **Registration:** Registers both `nvstreammux` and `nvstreamdemux` element factories [src/gst-plugins/gst-nvmultistream2/gstnvmultistream.cpp:47-53]().

### nvmultiurisrcbin and nvdynamicsrcbin
These high-level bins simplify dynamic multi-source pipelines by internally managing the lifecycle of decoders, demuxers, and source pads.
* **`nvdynamicsrcbin`:** Enables runtime addition and deletion of video sources without tearing down the active pipeline.
* **`nvmultiurisrcbin`:** Integrates built-in REST control endpoints and dynamic source provisioning, translating REST requests into internal GStreamer bus messages and control events [src/gst-plugins/gst-nvmodelmux/gstnvmodelmux_control.c:21-38]().

**Stream Muxing & Source Management Architecture**
```mermaid
graph TD
    subgraph "Source Space"
        Src1["GstSource 1"]
        Src2["GstSource N"]
    end

    subgraph "Management Bins"
        DynSrc["nvdynamicsrcbin"]
        MultiURI["nvmultiurisrcbin"]
    end

    subgraph "Multiplexing Core"
        Mux["nvstreammux (gstnvmultistream.cpp)"]
        Demux["nvstreamdemux"]
    end

    Src1 --> DynSrc
    Src2 --> MultiURI
    DynSrc --> Mux
    MultiURI --> Mux
    Mux -->|NvBufSurface Batch| Demux
```
**Sources:** [src/gst-plugins/gst-nvmultistream2/gstnvmultistream.cpp:1-85](), [src/gst-plugins/gst-nvmodelmux/gstnvmodelmux_control.c:18-50]()

---

## Inference Plugins

DeepStream provides two primary inference plugins to execute deep learning models via TensorRT or Triton Inference Server.

### nvinfer
The `nvinfer` plugin integrates NVIDIA TensorRT directly into the GStreamer pipeline.
* **Functionality:** Handles ROI cropping, color conversion, scaling, batching, and custom bounding-box parsing.
* **Library Binding:** Relies on `libnvds_infer.so` and the `NvDsInferContext` API [src/utils/README.md:32]().

### nvinferserver
The `nvinferserver` plugin interfaces with the NVIDIA Triton Inference Server, supporting multi-framework backends (TensorRT, PyTorch, ONNX, TensorFlow) and remote model execution.
* **Library Binding:** Relies on `libnvds_inferserver.so` and `NvDsInferServerContext` [src/utils/README.md:33]().

**Inference Subsystem Mapping**
```mermaid
graph TD
    subgraph "GstPluginLayer"
        GstInference["gst-nvinfer / gst-nvinferserver"]
    end

    subgraph "CoreLibraryLayer"
        InferContext["NvDsInferContext (libnvds_infer.so)"]
        ServerContext["NvDsInferServerContext (libnvds_inferserver.so)"]
    end

    subgraph "ExecutionEngine"
        TRT["TensorRT Runtime"]
        Triton["Triton Server Client"]
    end

    GstInference -->|Calls API| InferContext
    GstInference -->|Calls API| ServerContext
    InferContext --> TRT
    ServerContext --> Triton
```
**Sources:** [src/utils/README.md:28-35](), [src/README.md:96-103]()

---

## Model Muxing and Parallel Inference

### nvmodelmux
The `nvmodelmux` plugin enables dynamic model switching and A/B model testing by multiplexing inference requests and routing streams across multiple model execution branches.
* **Control Plane:** Features an embedded native control mechanism that handles runtime stream-to-model routing configurations and state queries [src/gst-plugins/gst-nvmodelmux/gstnvmodelmux_control.c:19-38]().
* **Metadata Synchronization:** Works alongside `nvdsmetamux` to merge metadata streams based on Presentation Time Stamps (PTS) across parallel pipeline branches [src/gst-plugins/gst-nvdsmetamux/README:32-34]().

**Sources:** [src/gst-plugins/gst-nvmodelmux/gstnvmodelmux_control.c:18-50](), [src/gst-plugins/gst-nvdsmetamux/README:1-87]()

---

## Tracking and Analytics

### nvtracker
The `nvtracker` plugin provides multi-object tracking by acting as a bridge wrapper around low-level tracker libraries (e.g., NvDCF, DeepSORT, IOU, NvSORT, MaskTracker) [src/utils/README.md:86]().
* **ReID Integration:** Supports embedding extraction models to maintain object identity across frames.

### nvdsanalytics
Performs spatial analytics such as line crossing, ROI intrusion detection, overcrowding analysis, and direction filtering.
* **Backend:** Implemented via `libnvds_analytics.so` [src/utils/README.md:46]().

**Sources:** [src/gst-plugins/gst-nvtracker/README](), [src/utils/README.md:44-47]()

---

## Visualization and OSD

### nvdsosd
The On-Screen Display (`nvdsosd`) plugin renders bounding boxes, text labels, and geometric overlays onto video frames using hardware acceleration.
* **Backend:** Leverages `libnvll_osd.so` for rendering operations [src/utils/README.md:62]().

### nvdewarper
Accepts 360-degree camera input and dewarps fisheye or panoramic video feeds into perspective-corrected rectangular surfaces.
* **Configuration:** Supports up to four configurable dewarped surfaces per frame across 18 projection types [docs/text/DS_plugin_gst-nvdewarper.mdx:5-12]().

**Sources:** [src/gst-plugins/gst-nvdsosd/README](), [docs/text/DS_plugin_gst-nvdewarper.mdx:1-30]()

---

## Vision Encoders and Text Embedders

### nvdsvisionencoder
A specialized plugin designed to generate ReID and vision embeddings for tracked objects.
* **Backends:** Supports both Triton Inference Server and TensorRT engines [src/gst-plugins/gst-nvdsvisionencoder-c/README.md:148-156]().
* **Metadata Attachment:** Properly populates and attaches `NVDS_TRACKER_OBJ_REID_META` containing feature sizes and host/device pointers (`NvDsObjReid`) [src/gst-plugins/gst-nvdsvisionencoder-c/README.md:194-202]().

### nvdstextembedder
A GStreamer Python plugin that generates natural language text embeddings using models such as SigLIP 2 Giant or DFN5B-CLIP [src/gst-plugins/gst-nvdstextembedder/README.md:18-28]().
* **Use Cases:** Designed to pair with `nvdsvisionencoder` for text-to-image search, zero-shot classification, and semantic retrieval [src/gst-plugins/gst-nvdstextembedder/README.md:24-30]().

**Vision and Text Embedding Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TextQuery["Text Query"]
        TextEmbedder["nvdstextembedder (SigLIP2/CLIP)"]
    end

    subgraph "VisionPipelineSpace"
        VideoFrame["GstBuffer + NvBufSurface"]
        VisionEncoder["nvdsvisionencoder (C/TRT/Triton)"]
        ReIDMeta["NvDsObjReid (NVDS_TRACKER_OBJ_REID_META)"]
    end

    TextQuery --> TextEmbedder
    VideoFrame --> VisionEncoder
    VisionEncoder -->|Attaches Meta| ReIDMeta
```
**Sources:** [src/gst-plugins/gst-nvdsvisionencoder-c/README.md:18-57](), [src/gst-plugins/gst-nvdstextembedder/README.md:18-35]()

---

## Messaging and High-Performance Transport

### nvmsgbroker and nvmsgconv
* **`nvmsgconv`:** Converts DeepStream metadata structures into standardized JSON or Protobuf payloads (e.g., DeepStream Schema, MEGA variants).
* **`nvmsgbroker`:** Transmits serialized messages to cloud endpoints and brokers via protocol adapters (Kafka, MQTT, Azure IoT Hub, AMQP, Redis) [src/apps/sample_apps/deepstream-test4/README:47-48]().

### nvdsudp (Rivermax Transport)
Provides high-performance UDP streaming utilizing the NVIDIA Rivermax SDK for ultra-low latency network transport of uncompressed video and metadata.
* **Prerequisites:** Requires Rivermax SDK libraries and development headers [src/gst-plugins/gst-nvdsudp/README:20-25]().

**Sources:** [src/apps/sample_apps/deepstream-test4/README:47-80](), [src/gst-plugins/gst-nvdsudp/README:1-25]()

---

## Templates and Custom Utilities

### nvdsvidtemplate
Provides a plugin template enabling developers to insert custom processing code into the pipeline while maintaining direct access to `NvBufSurface` (GPU memory) and `NvDsBatchMeta`.

### gst-dsexample-cuda
A reference plugin implementation demonstrating hardware-accelerated in-place CUDA operations using OpenCV CUDA modules (`cudaimgproc`, `cudafilters`) [src/gst-plugins/gst-dsexample-cuda/README:26-31]().

**Sources:** [src/gst-plugins/gst-nvdsvideotemplate/README](), [src/gst-plugins/gst-dsexample-cuda/README:1-35]()

---

## Summary Table of Plugins

| Plugin Name | Role / Function | Core Library / Dependency |
| :--- | :--- | :--- |
| `nvstreammux` / `nvstreammux2` | Multi-stream frame batching | `libnvds_streammux.so` [src/gst-plugins/gst-nvmultistream2/Makefile:60]() |
| `nvinfer` | TensorRT deep learning inference | `libnvds_infer.so` [src/utils/README.md:32]() |
| `nvinferserver` | Triton Inference Server client | `libnvds_inferserver.so` [src/utils/README.md:33]() |
| `nvmodelmux` | Dynamic model switching & A/B testing | `libnvdsgst_modelmux.so` |
| `nvtracker` | Multi-object tracking | `libnvds_nvmultiobjecttracker.so` [src/utils/README.md:86]() |
| `nvdsanalytics` | Spatial analytics & line crossing | `libnvds_analytics.so` [src/utils/README.md:46]() |
| `nvdsosd` | Hardware-accelerated OSD rendering | `libnvll_osd.so` [src/utils/README.md:62]() |
| `nvdsvisionencoder` | Object feature & ReID extraction | `libnvdsgst_visionencoder.so` [src/gst-plugins/gst-nvdsvisionencoder-c/README.md:82]() |
| `nvdstextembedder` | Text embedding generator (SigLIP/CLIP) | Python bindings / Transformers [src/gst-plugins/gst-nvdstextembedder/README.md:35-40]() |
| `nvmsgbroker` | Cloud protocol message broker | `libnvds_msgbroker.so` [src/utils/README.md:52]() |
| `nvdsudp` | Rivermax high-performance UDP transport | Rivermax SDK [src/gst-plugins/gst-nvdsudp/README:24-25]() |

**Sources:** [src/gst-plugins/gst-nvmultistream2/Makefile:60](), [src/utils/README.md:26-86](), [src/gst-plugins/gst-nvdsvisionencoder-c/README.md:82-86](), [src/gst-plugins/gst-nvdstextembedder/README.md:35-40](), [src/gst-plugins/gst-nvdsudp/README:24-25]()

---

# Page: Inference Engine Layer

# Inference Engine Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [docs/text/DS_3D_Custom_Manual.mdx](docs/text/DS_3D_Custom_Manual.mdx)
- [docs/text/DS_Can_Orientation.mdx](docs/text/DS_Can_Orientation.mdx)
- [docs/text/DS_TAO_integration.mdx](docs/text/DS_TAO_integration.mdx)
- [docs/text/DS_plugin_gst-nvdsxfer.mdx](docs/text/DS_plugin_gst-nvdsxfer.mdx)
- [docs/text/DS_plugin_gst-nvinfer.mdx](docs/text/DS_plugin_gst-nvinfer.mdx)
- [docs/text/DS_plugin_gst-nvinferaudio.mdx](docs/text/DS_plugin_gst-nvinferaudio.mdx)
- [docs/text/DS_plugin_gst-nvtracker.mdx](docs/text/DS_plugin_gst-nvtracker.mdx)
- [docs/text/DS_ref_app_deepstream.mdx](docs/text/DS_ref_app_deepstream.mdx)
- [includes/NVWarp360.h](includes/NVWarp360.h)
- [includes/gst-nvcommon.h](includes/gst-nvcommon.h)
- [includes/nv_aisle_csvparser.hpp](includes/nv_aisle_csvparser.hpp)
- [includes/nv_spot_csvparser.hpp](includes/nv_spot_csvparser.hpp)
- [includes/nvtx_helper.h](includes/nvtx_helper.h)
- [src/apps/common/includes/deepstream_app_version.h](src/apps/common/includes/deepstream_app_version.h)
- [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/Makefile](src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/Makefile)
- [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.cu](src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.cu)
- [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp](src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp)
- [src/gst-plugins/gst-nvinfer/gstnvinfer.cpp](src/gst-plugins/gst-nvinfer/gstnvinfer.cpp)
- [src/gst-plugins/gst-nvinfereval/gstnvinfereval.c](src/gst-plugins/gst-nvinfereval/gstnvinfereval.c)
- [src/gst-plugins/gst-nvinfereval/nvds_eval_config.h](src/gst-plugins/gst-nvinfereval/nvds_eval_config.h)
- [src/gst-plugins/gst-nvinfereval/nvds_eval_engine.cpp](src/gst-plugins/gst-nvinfereval/nvds_eval_engine.cpp)
- [src/gst-plugins/gst-nvinfereval/nvds_eval_engine.h](src/gst-plugins/gst-nvinfereval/nvds_eval_engine.h)
- [src/gst-plugins/gst-nvinferserver/Makefile](src/gst-plugins/gst-nvinferserver/Makefile)
- [src/gst-plugins/gst-nvmodelmux/gstnvmodelmux_bin.c](src/gst-plugins/gst-nvmodelmux/gstnvmodelmux_bin.c)
- [src/gst-plugins/gst-nvmodelmux/gstnvmodelmux_config.c](src/gst-plugins/gst-nvmodelmux/gstnvmodelmux_config.c)
- [src/gst-plugins/gst-nvmodelmux/gstnvmodelmux_control.c](src/gst-plugins/gst-nvmodelmux/gstnvmodelmux_control.c)
- [src/gst-plugins/gst-nvmodelmux/gstnvmodelmux_model_status.c](src/gst-plugins/gst-nvmodelmux/gstnvmodelmux_model_status.c)
- [src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.cpp](src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.cpp)
- [src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.h](src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.h)

</details>



The Inference Engine Layer is the core subsystem of the NVIDIA DeepStream SDK responsible for executing hardware-accelerated deep learning inference. It abstracts the complexities of TensorRT and Triton Inference Server behind unified GStreamer plugins (`nvinfer` and `nvinferserver`) and robust utility libraries (`nvdsinfer` and `nvdsinferserver`). This layer manages model loading, engine creation, input batching, zero-copy memory mapping, preprocessing/postprocessing pipelines, and live evaluation gating.

## System Architecture & Component Mapping

The inference subsystem bridges high-level GStreamer elements with low-level C++ inference contexts and backend runtimes.

### Core Architecture Components
*   **`nvinfer` (`gst-nvinfer`)**: TensorRT-based inference plugin supporting primary (`pgie`) and secondary (`sgie`) object detection, classification, and segmentation [src/gst-plugins/gst-nvinfer/gstnvinfer.cpp:1-186]().
*   **`nvinferserver` (`gst-nvinferserver`)**: Triton Inference Server client plugin supporting TensorRT, ONNX, TensorFlow, and PyTorch backends via gRPC or C-API.
*   **`nvdspreprocess` (`gst-nvdspreprocess`)**: Custom preprocessing plugin providing ROI extraction, scaling, and normalization prior to inference.
*   **`nvdspostprocess` (`gst-nvdspostprocess`)**: Standalone postprocessing plugin for parsing raw detection and classification output tensors.
*   **`nvinfereval` (`gst-nvinfereval`)**: Live inference accuracy evaluation plugin providing A/B model promotion gating.

### Code Entity Mapping Diagram

The following diagram maps functional subsystem names directly to their underlying code entities, classes, and shared libraries.

```mermaid
graph TD
    subgraph "GStreamer Plugin Space"
        GstNvInfer["GstNvInfer (gstnvinfer.cpp)"]
        GstNvInferServer["GstNvInferServer (gstnvinferserver.cpp)"]
        GstNvPreProcess["GstNvPreProcess (gstnvdspreprocess.cpp)"]
        GstNvPostProcess["GstNvPostProcess (gstnvdspostprocess.cpp)"]
        GstNvInferEval["GstNvInferEval (gstnvinfereval.c)"]
    end

    subgraph "Core Library & API Space"
        CtxAPI["NvDsInferContext (nvdsinfer_context.cpp)"]
        LibInfer["libnvds_infer.so (nvdsinfer)"]
        LibInferSrv["libnvds_inferserver.so (nvdsinferserver)"]
        EvalEngine["NvDsEvalEngine (nvds_eval_engine.cpp)"]
    end

    subgraph "Backend Runtime Space"
        TRT["TensorRT ICudaEngine / IExecutionContext"]
        Triton["Triton Inference Server Backends"]
    end

    GstNvInfer --> LibInfer
    LibInfer --> CtxAPI
    CtxAPI --> TRT

    GstNvInferServer --> LibInferSrv
    LibInferSrv --> Triton

    GstNvPreProcess --> LibInfer
    GstNvPostProcess --> LibInfer
    GstNvInferEval --> EvalEngine
```
Sources: [src/gst-plugins/gst-nvinfer/gstnvinfer.cpp:1-186]()

---

## Data Flow: From Buffer to Metadata

The inference data flow moves from GStreamer video buffers (`GstBuffer` containing `NvBufSurface`) through normalization, hardware inference execution, tensor extraction, and custom postprocessing parsing into metadata (`NvDsBatchMeta`).

### Inference Data Flow and Code Mapping Diagram

```mermaid
sequenceDiagram
    participant Buffer as GstBuffer (gstnvinfer.cpp)
    participant PreProc as ROIConversion (roi_conversion.hpp)
    participant InferCtx as NvDsInferContext (gstnvinfer.cpp)
    participant Parser as DataWriter (roi_conversion.cu)
    participant Meta as NvDsBatchMeta (gstnvdsmeta.h)

    Buffer->>PreProc: Input batched frames / ROIs
    Note over PreProc: Color space conversion, mean subst., scaling
    PreProc->>InferCtx: Normalized input tensors (NCHW / NHWC)
    Note over InferCtx: TensorRT / Triton execution
    InferCtx->>Parser: Raw output tensors (host/device pointers)
    Parser->>Meta: Attach bounding boxes, classes & confidences
```
Sources: [src/gst-plugins/gst-nvinfer/gstnvinfer.cpp:1-186](), [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp:23-96](), [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.cu:30-148]()

---

## The NvDsInferContext API

`NvDsInferContext` is the underlying C++ API wrapper utilized by `nvinfer` to manage the entire TensorRT lifecycle. 

### Key Responsibilities of `NvDsInferContext`
1.  **Model Loading & Building**: Parses configuration structures, loads ONNX/Caffe/UFF models, or deserializes pre-compiled TensorRT `.engine` files.
2.  **Queue & Batch Management**: Manages asynchronous stream queues and batched memory buffers across multiple input streams.
3.  **Zero-Copy Execution**: Maps `NvBufSurface` device pointers directly into TensorRT bindings without host-device memory roundtrips.

Sources: [src/gst-plugins/gst-nvinfer/gstnvinfer.cpp:1-186]()

---

## Custom Bounding-Box & Tensor Parsers

When models output raw tensors instead of standard parsed bounding boxes, DeepStream invokes custom parser libraries via dynamic loading (`dlopen`). Developers implement parsing callbacks matching public interface signatures.

### Example: Custom ROI Conversion and Preprocessing Implementation
The custom preprocessing library structure (`ROIConversion` and `Task`) defines ROI extraction and tensor scaling parameters before inference execution [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp:23-96](). The CUDA kernel implementation executes parallel pixel transformations and format conversions [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.cu:30-148]().

```cpp
// Example reference to ROIConversion task struct definition
struct Task{
    int x0, y0, x1, y1;
    const void *input_planes[3];
    int input_width, input_height;
    int input_stride;
    void* output;
    int output_width, output_height;
    float affine_matrix[6];
    ...
};
```
Sources: [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp:66-81](), [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.cu:30-148]()

| Parser Type | Configuration Property | Reference Implementation / Header |
| :--- | :--- | :--- |
| **Object Detection** | `parse-bbox-func-name` | Custom bounding box parsing callbacks [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp:23-96]() |
| **Classification** | `parse-classifier-func-name` | Softmax classification parsing callbacks |
| **Preprocessing Lib** | `custom-lib-name` | `libcustom2d_preprocess.so` [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/Makefile:49-49]() |

Sources: [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp:23-96](), [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/Makefile:49-49]()

---

## Pre-Processing and Post-Processing Subsystems

### `nvdspreprocess` (`gst-nvdspreprocess`)
Performs multi-ROI crop, tensor preparation, scaling, and normalization before inference [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/Makefile:49-49](). By configuring custom preprocessing libraries (such as `libcustom2d_preprocess.so`), applications can execute optimized CUDA kernels for warping and scaling.

### `nvdspostprocess` (`gst-nvdspostprocess`)
Decouples tensor parsing from inference execution. It requires `nvinfer` or `nvinferserver` to run with tensor output enabled, attaching raw output tensors to frame/object metadata so downstream elements or separate worker threads can perform parsing asynchronously.

Sources: [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/Makefile:49-49]()

---

## Live Inference Evaluation (`nvinfereval`)

The `nvinfereval` (`gst-nvinfereval`) plugin provides live inference accuracy evaluation and A/B model promotion gating within running pipelines. It compares primary model outputs against shadow models or ground-truth annotations using evaluation engines defined in `src/gst-plugins/gst-nvinfereval/`.

Sources: [src/gst-plugins/gst-nvinfer/gstnvinfer.cpp:1-186]()

---

## Summary of Inference Utility Libraries

| Library Name | Output Shared Object | Key Functional Scope |
| :--- | :--- | :--- |
| `nvdsinfer` | `libnvds_infer.so` | TensorRT engine wrapper and `NvDsInferContext` API |
| `nvdsinferserver` | `libnvds_inferserver.so` | Triton Inference Server client and Protobuf wrapper |
| `nvdsinfer_customparser` | `libnvdsinfer_customparser.so` | Reference bounding-box and classifier parsers |
| `nvdsinferutils` | `libnvds_inferutils.so` | DBScan clustering and TAO/TLT model decoder helpers |

Sources: [src/gst-plugins/gst-nvinfer/gstnvinfer.cpp:1-186]()

---

# Page: Multi-Object Tracking

# Multi-Object Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/DS_inference_builder_mcp_expectation_2.gif](docs/content/DS_inference_builder_mcp_expectation_2.gif)
- [docs/content/NvDCF_PNv2.3_lvl3_reassoc_CorrResp[1].gif](docs/content/NvDCF_PNv2.3_lvl3_reassoc_CorrResp[1].gif)
- [docs/content/NvDCF_PNv2.3_lvl3_reassoc_CorrResp[6].gif](docs/content/NvDCF_PNv2.3_lvl3_reassoc_CorrResp[6].gif)
- [docs/content/NvDCF_PNv2.3_lvl5_reassoc_CorrResp[1].gif](docs/content/NvDCF_PNv2.3_lvl5_reassoc_CorrResp[1].gif)
- [docs/content/NvDCF_PNv2.3_lvl5_reassoc_CorrResp[4].gif](docs/content/NvDCF_PNv2.3_lvl5_reassoc_CorrResp[4].gif)
- [docs/content/NvDCF_PNv2.3_lvl5_reassoc_CorrResp[5].gif](docs/content/NvDCF_PNv2.3_lvl5_reassoc_CorrResp[5].gif)
- [docs/content/NvDCF_PNv2.3_lvl5_reassoc_CorrResp[6].gif](docs/content/NvDCF_PNv2.3_lvl5_reassoc_CorrResp[6].gif)
- [docs/content/NvDCF_RN10_lvl5_reassoc_CorrResp[0].gif](docs/content/NvDCF_RN10_lvl5_reassoc_CorrResp[0].gif)
- [docs/content/NvDCF_RN10_lvl5_reassoc_CorrResp[187].gif](docs/content/NvDCF_RN10_lvl5_reassoc_CorrResp[187].gif)
- [docs/content/NvDCF_RN10_lvl5_reassoc_CorrResp[191].gif](docs/content/NvDCF_RN10_lvl5_reassoc_CorrResp[191].gif)
- [docs/text/DS_3D_Custom_Manual.mdx](docs/text/DS_3D_Custom_Manual.mdx)
- [docs/text/DS_Can_Orientation.mdx](docs/text/DS_Can_Orientation.mdx)
- [docs/text/DS_TAO_integration.mdx](docs/text/DS_TAO_integration.mdx)
- [docs/text/DS_plugin_gst-nvdsxfer.mdx](docs/text/DS_plugin_gst-nvdsxfer.mdx)
- [docs/text/DS_plugin_gst-nvinfer.mdx](docs/text/DS_plugin_gst-nvinfer.mdx)
- [docs/text/DS_plugin_gst-nvinferaudio.mdx](docs/text/DS_plugin_gst-nvinferaudio.mdx)
- [docs/text/DS_plugin_gst-nvtracker.mdx](docs/text/DS_plugin_gst-nvtracker.mdx)
- [docs/text/DS_ref_app_deepstream.mdx](docs/text/DS_ref_app_deepstream.mdx)
- [src/utils/nvds_logger/README](src/utils/nvds_logger/README)
- [src/utils/nvds_logger/setup_nvds_logger.sh](src/utils/nvds_logger/setup_nvds_logger.sh)
- [src/utils/nvmultiobjecttracker/model/tracker_ReID/README](src/utils/nvmultiobjecttracker/model/tracker_ReID/README)

</details>



## Purpose and Scope

This page provides full technical documentation for Section 2.3 of the DeepStream SDK architecture: the **Multi-Object Tracking (MOT)** subsystem. It covers the `nvtracker` GStreamer plugin (`src/gst-plugins/gst-nvtracker/`) and the low-level `NvMultiObjectTracker` library (`libnvds_nvmultiobjecttracker.so`), detailing the supported tracker algorithms (**NvDCF**, **DeepSORT**, **IOU**, **NvSORT**, **MaskTracker**), deep learning **ReID** and segmentation model integration, tracker YAML configurations, and subsystem logging via `nvds_logger`.

Sources: [docs/text/DS_plugin_gst-nvtracker.mdx:5-15](), [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:18-26]()

---

## 1. Architecture and Component Interaction

The DeepStream tracking subsystem is decoupled into two primary layers:
1. **GStreamer Plugin Layer (`gst-nvtracker`)**: Manages buffer format transformations (converting input `NV12` or `RGBA` frames to the resolution and format required by the tracker) and communicates updates back into `NvDsBatchMeta` [docs/text/DS_plugin_gst-nvtracker.mdx:5-13]().
2. **Low-Level Library Layer (`libnvds_nvmultiobjecttracker.so`)**: Implements the `NvDsTracker` API, executing batched tracking operations via `NvMOT_Process` and retrieving auxiliary tracker data via `NvMOT_RetrieveMiscData` [docs/text/DS_plugin_gst-nvtracker.mdx:5-9]().

### Tracker System Architecture and Code Entities

The following diagram bridges the natural language concepts of tracking execution to the underlying code entities, plugins, and API functions.

**Tracker System Architecture and Code Entities**
```mermaid
graph TD
    GstBufferNode["GstBuffer (with NvDsBatchMeta)"] -->|"Processed by"| GstPlugin["GstNvTrackerPlugin (gst-nvtracker)"]
    GstPlugin -->|"Calls NvMOT_Process"| MotLib["NvMultiObjectTrackerLib (libnvds_nvmultiobjecttracker.so)"]
    MotLib -->|"Invokes NvMOT_RetrieveMiscData"| MiscData["NvMOTTrackerMiscData"]
    GstPlugin -->|"Updates Metadata"| ObjectMeta["NvDsObjectMeta & NvDsBatchMeta"]
    
    subgraph "Configuration Space"
        YamlConfig["YamlConfig (ll-config-file)"] -.->|Configures| GstPlugin
    end
```

Sources: [docs/text/DS_plugin_gst-nvtracker.mdx:5-13]()

---

## 2. Supported Tracker Algorithms

The `libnvds_nvmultiobjecttracker.so` library offers multiple algorithms optimized for varying accuracy and compute trade-offs:

| Algorithm | Key Characteristics | Supported Input Formats |
| :--- | :--- | :--- |
| **IOU Tracker** | Uses Intersection-Over-Union (IOU) bounding box overlap between consecutive frames; acts as a lightweight baseline. | None (No video frames required) [docs/text/DS_plugin_gst-nvtracker.mdx:5-17]() |
| **NvSORT** | NVIDIA-enhanced Simple Online and Realtime Tracking using cascaded data association and Kalman Filters. | None [docs/text/DS_plugin_gst-nvtracker.mdx:5-18]() |
| **NvDeepSORT** | Online tracking with a Deep Association Metric (DeepSORT), combining cosine metric learning and ReID networks. | NV12 / RGBA [docs/text/DS_plugin_gst-nvtracker.mdx:5-19]() |
| **NvDCF** | Discriminative Correlation Filter tracker that maintains independent object tracking even during detector misses. | NV12 / RGBA [docs/text/DS_plugin_gst-nvtracker.mdx:5-20]() |
| **MaskTracker** | Simultaneous multi-object tracking and segmentation using SAM2 (Segment Anything Model 2) with memory bank support. | NV12 / RGBA [docs/text/DS_plugin_gst-nvtracker.mdx:5-21]() |

Sources: [docs/text/DS_plugin_gst-nvtracker.mdx:5-23]()

---

## 3. Deep Learning Model Integration

Advanced trackers such as `NvDeepSORT`, `NvDCF` (accuracy mode), and `MaskTracker` rely on TensorRT-accelerated deep learning models for feature embedding and segmentation.

### Deep Learning Model Integration Pipeline and Configuration Entities

The following diagram associates deep learning models and configuration files with their corresponding tracking systems.

**Deep Learning Model Integration Pipeline and Configuration Entities**
```mermaid
graph TD
    MaskConfig["config_tracker_MaskTracker.yml"] -->|Loads Module| SegmenterConfig["config_tracker_module_Segmenter.yml"]
    SegmenterConfig -->|Executes SAM2| Sam2ONNX["image_encoder.onnx, mask_decoder.onnx, memory_attention.onnx, memory_encoder.onnx"]
    
    ReIDConfig["config_tracker_NvDCF_accuracy.yml"] -->|Loads Model| TaoReID["resnet50_market1501.etlt (NVIDIA TAO ReidentificationNet)"]
    CustomConfig["Custom Tracker YAML"] -->|Loads Custom Model| CustomONNX["Custom ReID ONNX Model"]
```

Sources: [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:41-134]()

### Re-Identification (ReID) Models
* **NVIDIA TAO ReidentificationNet**: Recommended for person re-identification. The model file (`resnet50_market1501.etlt`) is downloaded from NGC and compiled on the fly by TensorRT [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:88-101]().
* **Custom ONNX Models**: Supported by defining custom embedding dimensions and input parameters in the tracker YAML file [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:116-134]().

Sources: [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:82-134]()

### SAM2-based Segmentation (MaskTracker)
`MaskTracker` uses Meta's SAM2 foundation model. Exporting the SAM2 modules generates four distinct ONNX models used by the tracker's segmenter module:
1. `image_encoder.onnx` [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:62]()
2. `mask_decoder.onnx` [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:63]()
3. `memory_attention.onnx` [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:64]()
4. `memory_encoder.onnx` [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:65]()

Sources: [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:41-68]()

---

## 4. Tracker Configuration Management

The `nvtracker` plugin reads low-level configuration properties via the `ll-config-file` property [docs/text/DS_plugin_gst-nvtracker.mdx:13-14](). 

### Key Customization Parameters
* `reidFeatureSize`: Size of the ReID feature vector (e.g., `128`) [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:125]().
* `inferDims`: Input dimensions for the ReID model, formatted as `[C, H, W]` [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:126]().
* `networkMode`: TensorRT precision mode (`0` for FP32, `1` for INT8, `2` for FP16) [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:127]().
* `addFeatureNormalization`: Enables L2 normalization of feature vectors prior to association (`0` or `1`) [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:132]().

Sources: [docs/text/DS_plugin_gst-nvtracker.mdx:13-14](), [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:121-134]()

---

## 5. System Logging Subsystem (`nvds_logger`)

The tracking subsystem utilizes `nvds_logger`, an `rsyslog`-based logging library, to manage and filter diagnostic output across simultaneous DeepStream pipeline executions [src/utils/nvds_logger/README:16-23]().

### Logging Execution Flow

**Logging Execution Flow**
```mermaid
sequenceDiagram
    participant App as "DeepStream Application / Tracker"
    participant Logger as "nvds_logger API"
    participant Rsyslog as "rsyslogd Service"
    participant LogFile as "/var/log/nvds/ds.log"

    App->>Logger: nvds_log_open()
    App->>Logger: nvds_log("DSLOG: Tracker event")
    Logger->>Rsyslog: Emit Syslog Event (Severity <= 6)
    Rsyslog->>LogFile: Write entry via 11-nvds.conf rules
    App->>Logger: nvds_log_close()
```

Sources: [src/utils/nvds_logger/README:34-44](), [src/utils/nvmultiobjecttracker/model/tracker_ReID/README:1-16](), [src/utils/nvds_logger/setup_nvds_logger.sh:47-68]()

---

# Page: Metadata Muxing & Parallel Inference

# Metadata Muxing & Parallel Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/apps/reference_apps/.gitattributes](src/apps/reference_apps/.gitattributes)
- [src/apps/reference_apps/deepstream_parallel_inference_app/README.md](src/apps/reference_apps/deepstream_parallel_inference_app/README.md)
- [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/bodypose_yolo/source4_1080p_dec_parallel_infer.yml](src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/bodypose_yolo/source4_1080p_dec_parallel_infer.yml)
- [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/bodypose_yolo/sources_4_rtsp.csv](src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/bodypose_yolo/sources_4_rtsp.csv)
- [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/bodypose_yolo_lpr/source4_1080p_dec_parallel_infer.yml](src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/bodypose_yolo_lpr/source4_1080p_dec_parallel_infer.yml)
- [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/bodypose_yolo_lpr/sources_4_rtsp.csv](src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/bodypose_yolo_lpr/sources_4_rtsp.csv)
- [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/bodypose_yolo_win1/source4_1080p_dec_parallel_infer.yml](src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/bodypose_yolo_win1/source4_1080p_dec_parallel_infer.yml)
- [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/bodypose_yolo_win1/sources_4_rtsp.csv](src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/bodypose_yolo_win1/sources_4_rtsp.csv)
- [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle0_lpr_analytic/source4_1080p_dec_parallel_infer.yml](src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle0_lpr_analytic/source4_1080p_dec_parallel_infer.yml)
- [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle0_lpr_analytic/sources_4_rtsp.csv](src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle0_lpr_analytic/sources_4_rtsp.csv)
- [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle_lpr_analytic/source4_1080p_dec_parallel_infer.yml](src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle_lpr_analytic/source4_1080p_dec_parallel_infer.yml)
- [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle_lpr_analytic/sources_4_rtsp.csv](src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle_lpr_analytic/sources_4_rtsp.csv)
- [src/apps/reference_apps/deepstream_parallel_inference_app/tritonserver/build_engine.sh](src/apps/reference_apps/deepstream_parallel_inference_app/tritonserver/build_engine.sh)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/bevfusion/build_bevfusion_model.sh](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/bevfusion/build_bevfusion_model.sh)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/clocks.sh](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/clocks.sh)
- [src/apps/sample_apps/deepstream-can-orientation-app/prepare_sample_data.sh](src/apps/sample_apps/deepstream-can-orientation-app/prepare_sample_data.sh)
- [src/apps/tao_apps/deepstream_app_tao_configs/triton_server_grpc.md](src/apps/tao_apps/deepstream_app_tao_configs/triton_server_grpc.md)
- [src/apps/tao_apps/triton_server_grpc.md](src/apps/tao_apps/triton_server_grpc.md)
- [src/gst-plugins/gst-nvdsmetamux/README](src/gst-plugins/gst-nvdsmetamux/README)

</details>



The `nvdsmetamux` plugin and the `deepstream_parallel_inference_app` provide a framework for running multiple inference models concurrently on the same or different video streams within a single DeepStream pipeline [src/apps/reference_apps/deepstream_parallel_inference_app/README.md:18-20](), [src/gst-plugins/gst-nvdsmetamux/README:31-33](). This architecture enables complex multi-model workloads—such as running a vehicle detector in one branch and a human pose estimator in another—and merges their metadata into a single unified stream for downstream processing like OSD or message brokers [src/apps/reference_apps/deepstream_parallel_inference_app/README.md:18-30](), [src/gst-plugins/gst-nvdsmetamux/README:31-40]().

Sources:
* [src/apps/reference_apps/deepstream_parallel_inference_app/README.md:18-30]()
* [src/gst-plugins/gst-nvdsmetamux/README:31-40]()

## Metadata Muxing Subsystem (`nvdsmetamux`)

The `gst-nvdsmetamux` plugin performs batch metadata muxing for the same source and frame across multiple parallel pipeline branches [src/gst-plugins/gst-nvdsmetamux/README:31-33](). It handles synchronization of metadata arriving at varying intervals due to differing inference execution times.

### PTS-Based Synchronization & Properties

Synchronization relies on Presentation Time Stamps (PTS). The plugin searches for the nearest frame PTS of the same source ID across incoming sink pads [src/gst-plugins/gst-nvdsmetamux/README:31-36]().

*   **`pts-tolerance`**: Time difference tolerance (in microseconds) when searching for the matching frame PTS [src/gst-plugins/gst-nvdsmetamux/README:61-63](). If the timestamp delta exceeds this threshold, metadata is excluded from the current output batch [src/gst-plugins/gst-nvdsmetamux/README:81-83]().
*   **`active-pad`**: Specifies the primary sink pad whose video buffer and timing dictate the base synchronization target forwarded to the source pad [src/gst-plugins/gst-nvdsmetamux/README:43-45](), [src/gst-plugins/gst-nvdsmetamux/README:80-80]().
*   **`latency`**: Additional live-mode latency allowing upstream elements extra time to produce buffers for the current position [src/gst-plugins/gst-nvdsmetamux/README:49-51]().

Sources:
* [src/gst-plugins/gst-nvdsmetamux/README:31-85]()

### Configuration Format

The plugin accepts a configuration file defining grouping and source routing keys:

| Group | Config Key | Description |
| :--- | :--- | :--- |
| `[property]` | `enable` | Enables metadata muxing operations [src/gst-plugins/gst-nvdsmetamux/README:79-79](). |
| `[property]` | `active-pad` | Base sink pad for branch synchronization [src/gst-plugins/gst-nvdsmetamux/README:80-80](). |
| `[property]` | `pts-tolerance` | Threshold for dropping non-synchronized branch metadata [src/gst-plugins/gst-nvdsmetamux/README:81-83](). |
| `[group]` | `src-ids-model-<gie-id>` | Semicolon-separated list of source IDs to output for a specific GIE unique ID (e.g., `src-ids-model-3: 0;1;3`) [src/gst-plugins/gst-nvdsmetamux/README:83-85](). |

Sources:
* [src/gst-plugins/gst-nvdsmetamux/README:75-86]()

## Parallel Inference Application (`deepstream_parallel_inference_app`)

The reference application under `src/apps/reference_apps/deepstream_parallel_inference_app/` constructs multi-branch topologies where subsets of sources are routed to distinct inference engines (`nvinfer` or `nvinferserver`) [src/apps/reference_apps/deepstream_parallel_inference_app/README.md:18-28]().

### Branched Pipeline Architecture & Entity Mapping

The application uses YAML configurations to establish branches (`branchX`) linked to primary inference identifiers (`pgie-id`) [src/apps/reference_apps/deepstream_parallel_inference_app/README.md:108-110]().

**Diagram: Parallel Inference Component Mapping**
```mermaid
graph TD
    subgraph "Configuration Space"
        Y_PGIE["primary-gie0"]
        Y_BRANCH["branch0"]
        Y_MUX["streammux"]
        Y_METAMUX["meta-mux"]
    end

    subgraph "Code Entity Space"
        G_NVINFER["NvDsInferContext / gst-nvinfer"]
        G_TEE["GstTee / NvStreamDemux"]
        G_METAMUX_PLUG["GstNvDsMetaMux"]
        G_NVSTREAMMUX["GstNvStreamMux"]
    end

    Y_PGIE -.->|"instantiates"| G_NVINFER
    Y_BRANCH -.->|"routes source IDs via"| G_TEE
    Y_MUX -.->|"manages batching in"| G_NVSTREAMMUX
    Y_METAMUX -.->|"controls merging in"| G_METAMUX_PLUG
```
Sources:
* [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle_lpr_analytic/source4_1080p_dec_parallel_infer.yml:177-198]()
* [src/gst-plugins/gst-nvdsmetamux/README:32-39]()

### Pipeline Data Flow

After decoding and initial stream multiplexing (`gst-nvstreammux`), buffers are split across parallel paths, processed by independent inference and tracking blocks, and recombined via `gst-nvdsmetamux` before OSD and sink distribution [src/apps/reference_apps/deepstream_parallel_inference_app/README.md:18-28]().

**Diagram: Parallel Inference Data Flow**
```mermaid
flowchart LR
    Sources["Sources"] --> Mux["gst-nvstreammux"]
    Mux --> Tee["GstTee"]
    
    Tee --> Branch0["Branch 0 (YOLO / Detect)"]
    Tee --> Branch1["Branch 1 (BodyPose / SGIE)"]
    Tee --> Branch2["Branch 2 (Analytics)"]
    
    Branch0 --> MetaMux["GstNvDsMetaMux"]
    Branch1 --> MetaMux
    Branch2 --> MetaMux
    
    MetaMux --> Tiler["nvmultistreamtiler"]
    Tiler --> OSD["nvdsosd"]
    OSD --> Sink["GstBufferPool / Sinks"]
```
Sources:
* [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle_lpr_analytic/source4_1080p_dec_parallel_infer.yml:16-180]()
* [src/gst-plugins/gst-nvdsmetamux/README:95-99]()

### YAML Configuration Semantics

Configuration files such as `source4_1080p_dec_parallel_infer.yml` define branch parameters and model bindings:

| Section | Key | Description |
| :--- | :--- | :--- |
| `primary-gieX` | `plugin-type` | Selects underlying inference wrapper (`0` for `nvinfer`, `1` for `nvinferserver`) [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle_lpr_analytic/source4_1080p_dec_parallel_infer.yml:179-180](). |
| `primary-gieX` | `gie-unique-id` | Unique integer identifier referenced by downstream metadata filters [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle_lpr_analytic/source4_1080p_dec_parallel_infer.yml:190-190](). |
| `branchX` | `pgie-id` | Associates the branch routing block with a specific `primary-gie` unique ID [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle_lpr_analytic/source4_1080p_dec_parallel_infer.yml:196-196](). |
| `branchX` | `src-ids` | Semicolon-delimited list of source IDs handled within the branch [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle_lpr_analytic/source4_1080p_dec_parallel_infer.yml:198-198](). |

Sources:
* [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/configs/apps/vehicle_lpr_analytic/source4_1080p_dec_parallel_infer.yml:177-222]()

---

# Page: Metadata Serialization & Utilities

# Metadata Serialization & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [includes/NVWarp360.h](includes/NVWarp360.h)
- [includes/gst-nvcommon.h](includes/gst-nvcommon.h)
- [includes/nv_aisle_csvparser.hpp](includes/nv_aisle_csvparser.hpp)
- [includes/nv_spot_csvparser.hpp](includes/nv_spot_csvparser.hpp)
- [includes/nvtx_helper.h](includes/nvtx_helper.h)
- [src/gst-plugins/gst-nvdsmetautils/audio_metadata_serialization/Makefile](src/gst-plugins/gst-nvdsmetautils/audio_metadata_serialization/Makefile)
- [src/gst-plugins/gst-nvdsmetautils/sei_serialization/Makefile](src/gst-plugins/gst-nvdsmetautils/sei_serialization/Makefile)
- [src/gst-plugins/gst-nvdsmetautils/video_metadata_serialization/Makefile](src/gst-plugins/gst-nvdsmetautils/video_metadata_serialization/Makefile)
- [src/gst-plugins/gst-nvinfer/gstnvinfer.cpp](src/gst-plugins/gst-nvinfer/gstnvinfer.cpp)
- [src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.cpp](src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.cpp)
- [src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.h](src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.h)

</details>



The `gst-nvdsmetautils` library provides a comprehensive suite of tools for serializing and deserializing DeepStream metadata. This is critical for high-performance transport scenarios where metadata must be preserved across process boundaries (IPC), network hops (UCX/RDMA), or embedded directly into video bitstreams (SEI). The library facilitates the conversion of complex `NvDsBatchMeta` structures into flat binary buffers that can be reconstructed at a remote endpoint.

### Architecture Overview

The serialization framework is primarily utilized by the `nvdsmetainsert` and `nvdsmetaextract` plugins to enable seamless metadata transport in distributed pipelines. It supports three primary data types: Video Metadata, Audio Metadata, and Supplemental Enhancement Information (SEI) for H.264/H.265 streams.

#### Metadata Serialization Data Flow
The following diagram illustrates how metadata is serialized for transport via the `nvdsgst_ucx` plugin, as seen in the `deepstream-ucx-test` application, linking conceptual pipeline nodes to code entities.

**Metadata Transport via UCX**
```mermaid
graph TD
    subgraph "ProducerNode"
        A["uridecodebin"] --> B["nvstreammux"]
        B --> C["nvinfer"]
        C --> D["nvdsmetainsert"]
        D --> E["nvdsgst_ucx_sink"]
    end

    subgraph "NetworkTransport"
        E -- "RDMA/UCX" --> F["nvdsgst_ucx_src"]
    end

    subgraph "ConsumerNode"
        F --> G["nvdsmetaextract"]
        G --> H["nvdsosd"]
        H --> I["filesink"]
    end
```
Sources: `[src/gst-plugins/gst-nvdsmetautils/video_metadata_serialization/Makefile:1-46]()`, `[src/gst-plugins/gst-nvdsmetautils/sei_serialization/Makefile:1-45]()`

---

### Key Components & Libraries

The serialization logic is divided into specialized libraries targeting different media types and transport requirements, governed by their respective Makefiles.

| Library | Purpose | Key Dependencies |
| :--- | :--- | :--- |
| `libnvds_video_metadata_serialization.so` | Serializes video `NvDsBatchMeta` using Protobuf. | `libprotobuf`, `json-glib`, `uuid` `[src/gst-plugins/gst-nvdsmetautils/video_metadata_serialization/Makefile:18-39]()` |
| `libnvds_audio_metadata_serialization.so` | Serializes audio-specific metadata for UCX transport. | `libprotobuf`, `json-glib` `[src/gst-plugins/gst-nvdsmetautils/audio_metadata_serialization/Makefile:18-39]()` |
| `libnvds_sei_serialization.so` | Embeds metadata into H.264/H.265 SEI NAL units. | `lgstnvdsseimeta`, `cuda` `[src/gst-plugins/gst-nvdsmetautils/sei_serialization/Makefile:40-55]()` |

Sources: `[src/gst-plugins/gst-nvdsmetautils/video_metadata_serialization/Makefile:43-46]()`, `[src/gst-plugins/gst-nvdsmetautils/audio_metadata_serialization/Makefile:42-45]()`, `[src/gst-plugins/gst-nvdsmetautils/sei_serialization/Makefile:33-36]()`

---

### Video and Audio Serialization

The video and audio serialization utilities use Google Protocol Buffers (Protobuf) to define a structured schema for metadata. This ensures version compatibility and efficient binary representation.

#### Implementation Details
1. **Schema Definition**: Metadata structures are defined in `.proto` files (e.g., `ds_meta.proto`), which are compiled into C++ classes via `protoc` during the build process `[src/gst-plugins/gst-nvdsmetautils/video_metadata_serialization/Makefile:59-61]()`.
2. **Serialization**: The plugin iterates through the `NvDsBatchMeta` attached to a `GstBuffer`, populates the Protobuf objects, and serializes them into a binary blob `[src/gst-plugins/gst-nvdsmetautils/video_metadata_serialization/Makefile:43-44]()`.
3. **Attachment**: The resulting binary blob is attached to the buffer as a custom metadata structure or embedded directly for downstream extraction.

Sources: `[src/gst-plugins/gst-nvdsmetautils/video_metadata_serialization/Makefile:43-61]()`, `[src/gst-plugins/gst-nvdsmetautils/audio_metadata_serialization/Makefile:42-60]()`

---

### SEI Serialization

Supplemental Enhancement Information (SEI) serialization allows metadata to be embedded directly into the video bitstream. This is particularly useful for recording or streaming scenarios where the metadata must stay synchronized with specific frames in a standard-compliant way.

#### Technical Mapping: SEI Logic
The following diagram maps the logical SEI serialization process to the underlying build and library entities.

**SEI Serialization Entity Mapping**
```mermaid
graph LR
    subgraph "LogicSpace"
        SEI_Logic["SEI_NAL_Unit_Insertion"]
        CUDA_Sync["CUDA_Memory_Sync"]
    end

    subgraph "CodeEntitySpace"
        Source["sei_serialization.cpp"]
        Lib["libnvds_sei_serialization.so"]
        GstMeta["lgstnvdsseimeta"]
        Helper["lnvdsgst_helper"]
    end

    SEI_Logic --> Source
    Source --> Lib
    Lib --> GstMeta
    Lib --> Helper
    CUDA_Sync --> Source
```
Sources: `[src/gst-plugins/gst-nvdsmetautils/sei_serialization/Makefile:33-55]()`

---

### UCX and IPC Transport Utilities

The transport utilities handle metadata across RDMA-enabled networks and IPC boundaries. They support specialized test cases and modes:

1. **Basic Video Transmission**: Raw frame transport without explicit metadata serialization `[src/gst-plugins/gst-nvdsmetautils/video_metadata_serialization/Makefile:24-38]()`.
2. **Video with Metadata**: Uses `libnvds_video_metadata_serialization.so` to convert inference detections into a binary format for transmission `[src/gst-plugins/gst-nvdsmetautils/video_metadata_serialization/Makefile:43-46]()`.
3. **Audio with Metadata**: Uses `libnvds_audio_metadata_serialization.so` to transmit audio buffers along with their associated metadata `[src/gst-plugins/gst-nvdsmetautils/audio_metadata_serialization/Makefile:42-45]()`.

#### Configuration and Environment
To use these utilities in a UCX or IPC environment, plugins are compiled with specific flags to include DeepStream headers, CUDA paths, and protocol buffer locations `[src/gst-plugins/gst-nvdsmetautils/video_metadata_serialization/Makefile:24-39]()`.

Sources: `[src/gst-plugins/gst-nvdsmetautils/video_metadata_serialization/Makefile:24-39]()`, `[src/gst-plugins/gst-nvdsmetautils/audio_metadata_serialization/Makefile:24-39]()`

---

# Page: Service Maker SDK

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

# Page: C++ Pipeline API

# C++ Pipeline API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [src/apps/sample_apps/deepstream-server/README](src/apps/sample_apps/deepstream-server/README)
- [src/apps/sample_apps/deepstream-test4/README](src/apps/sample_apps/deepstream-test4/README)
- [src/apps/sample_apps/deepstream-test5/README](src/apps/sample_apps/deepstream-test5/README)
- [src/gst-plugins/gst-dsexample-cuda/README](src/gst-plugins/gst-dsexample-cuda/README)
- [src/gst-plugins/gst-dsexample/README](src/gst-plugins/gst-dsexample/README)
- [src/gst-plugins/gst-nvdsudp/README](src/gst-plugins/gst-nvdsudp/README)
- [src/gst-plugins/gst-nvinfer/README](src/gst-plugins/gst-nvinfer/README)
- [src/service-maker/sources/apps/cpp/deepstream_3d_action_recognition_app/README](src/service-maker/sources/apps/cpp/deepstream_3d_action_recognition_app/README)
- [src/service-maker/sources/apps/cpp/deepstream_sr_test_app/README](src/service-maker/sources/apps/cpp/deepstream_sr_test_app/README)
- [src/service-maker/sources/apps/cpp/deepstream_test4_app/README](src/service-maker/sources/apps/cpp/deepstream_test4_app/README)
- [src/service-maker/sources/apps/python/flow_api/deepstream_3d_action_recognition_app/README](src/service-maker/sources/apps/python/flow_api/deepstream_3d_action_recognition_app/README)

</details>



The DeepStream Service Maker C++ API provides a high-level, fluent abstraction over GStreamer and GLib for constructing DeepStream pipelines. It allows developers to define complex vision AI workflows through declarative code or YAML configurations, significantly reducing the boilerplate required for manual GStreamer element management `[docs/text/DS_service_maker_cpp.mdx:1-189]()`.

## Pipeline Class Implementation

The core of the C++ Service Maker is the `deepstream::Pipeline` class defined in the Service Maker library headers. It manages the lifecycle of the underlying GStreamer `GstPipeline` and provides fluent methods for element addition, linking, buffer probe attachment, and execution control `[docs/text/DS_service_maker_cpp.mdx:30-44]`.

### Key Functions and Methods

| Function / Class | Description |
|---|---|
| `Pipeline(name)` | Initializes a new pipeline instance with a given string identifier `[docs/text/DS_service_maker_cpp.mdx:31]()`. |
| `add(plugin, name, ...properties)` | Instantiates a GStreamer element or bin (e.g., `nvurisrcbin`, `nvstreammux`, `nvinferbin`) and sets optional variadic property key-value pairs `[docs/text/DS_service_maker_cpp.mdx:32-36]()`. |
| `link(names...)` | Establishes linear sequential links between named element instances `[docs/text/DS_service_maker_cpp.mdx:37]()`. |
| `link({srcs}, {sinks})` | Establishes complex or request-pad links (such as connecting `nvstreammux` request pads `sink_%u`) `[docs/text/DS_service_maker_cpp.mdx:37]()`. |
| `attach(element_name, probe)` | Attaches a `BufferProbe` observer to inspect or modify batch metadata `[docs/text/DS_service_maker_cpp.mdx:93]()`. |
| `start()` | Sets the underlying GStreamer pipeline state to `GST_STATE_PLAYING` `[docs/text/DS_service_maker_cpp.mdx:38]()`. |
| `wait()` | Blocks the calling thread until the pipeline receives an EOS (End of Stream) or Error message `[docs/text/DS_service_maker_cpp.mdx:38]()`. |

Sources: `[docs/text/DS_service_maker_cpp.mdx:30-94]()`

### Pipeline Construction Flow

```mermaid
graph TD
    subgraph "C++ Service Maker Space"
        A["Pipeline::Pipeline(name)"] --> B["Pipeline::add(plugin, name, props)"]
        B --> C["Pipeline::link(elements...)"]
        C --> D["Pipeline::attach(name, probe)"]
        D --> E["Pipeline::start()"]
        E --> F["Pipeline::wait()"]
    end

    subgraph "GStreamer / GLib Entity Space"
        B -.-> B1["gst_element_factory_make()"]
        B -.-> B2["g_object_set()"]
        C -.-> C1["gst_element_link_many()"]
        C -.-> C2["gst_element_get_request_pad()"]
        D -.-> D1["gst_pad_add_probe()"]
        E -.-> E1["gst_element_set_state(GST_STATE_PLAYING)"]
        F -.-> F1["gst_bus_timed_pop_filtered()"]
    end

    B1 --- B2
    C1 --- C2
```
Sources: `[docs/text/DS_service_maker_cpp.mdx:30-94]()`

## YAML Graph Loading

Pipelines can be externalized into declarative YAML configuration files, allowing C++ applications to act as generic runners for different graph topologies without recompiling source code `[docs/text/DS_service_maker_cpp.mdx:143-189]()`.

```cpp
// Loading a pipeline from a YAML graph
Pipeline pipeline("my-pipeline", "config.yaml");
pipeline["src"].set("uri", argv[1]);
pipeline.start().wait();
```
Sources: `[docs/text/DS_service_maker_cpp.mdx:173-190]()`

## CMake Integration

To build a Service Maker C++ application, developers must link against `nvds_service_maker` and provide the correct paths to DeepStream headers and libraries using CMake `[docs/text/DS_service_maker_cpp.mdx:9-17]()`.

```cmake
cmake_minimum_required(VERSION 3.16)

project(Sample)
find_package(nvds_service_maker REQUIRED PATHS /opt/nvidia/deepstream/deepstream/service-maker/cmake)

add_executable(my-deepstream-app my_deepstream_app.cpp)
target_link_libraries(my-deepstream-app PRIVATE nvds_service_maker)
```
Sources: `[docs/text/DS_service_maker_cpp.mdx:9-17]()`

## Sample Applications

Service Maker includes a suite of C++ samples demonstrating various pipeline patterns and modules `[docs/text/DS_service_maker_cpp.mdx:1-190]()`.

### Core Test Applications
*   **deepstream-test1**: Basic single-stream object detection pipeline using `nvurisrcbin`, `nvinferbin`, `nvosdbin`, and `nveglglessink` `[docs/text/DS_service_maker_cpp.mdx:31-37]()`.
*   **deepstream-test2**: Extends detection with secondary classifiers and multi-object tracking.
*   **deepstream-test3**: Demonstrates multi-stream handling using `nvstreammux`.
*   **deepstream-test4**: Integrates cloud messaging via `nvmsgconv` and `nvmsgbroker`.
*   **deepstream-test5**: Supports dynamic source management via `nvmultiurisrcbin`.

### Specialized Samples
*   **deepstream-appsrc-test**: Feeds raw memory buffers into the pipeline using `appsrc`.
*   **deepstream-sr-test**: Implements Smart Recording for RTSP streams.
*   **deepstream-3d-action-recognition**: Uses `nvdspreprocess` for temporal sequence batching and 3D ConvNets.

### C++ Sample Entity Mapping

```mermaid
graph LR
    subgraph "C++ Sample Space"
        T1["deepstream-test1"]
        T4["deepstream-test4"]
        SR["deepstream-sr-test"]
        AR["deepstream-3d-action-recognition"]
    end

    subgraph "Underlying Plugin & Module Entities"
        T1 --- P["nvinferbin"]
        T1 --- O["nvosdbin"]
        T4 --- MB["nvmsgbroker"]
        T4 --- MC["nvmsgconv"]
        SR --- SRE["smart_recording_action"]
        AR --- PP["nvdspreprocess"]
    end
```
Sources: `[docs/text/DS_service_maker_cpp.mdx:31-37]()`

## Reusable Modules

Service Maker utilizes loadable shared-library modules that can be plugged into pipelines to extend functionality without altering core pipeline code `[docs/text/DS_service_maker_cpp.mdx:63-94]()`.

| Module / Component | Purpose |
|---|---|
| `BufferProbe::IBatchMetadataObserver` | Interface for inspecting batch and object metadata (e.g., `ObjectCounter`) `[docs/text/DS_service_maker_cpp.mdx:63-87]()` |
| `BufferProbe` | Encapsulates pad probe registration for data inspection and metric collection `[docs/text/DS_service_maker_cpp.mdx:93]()` |

Sources: `[docs/text/DS_service_maker_cpp.mdx:63-94]()`

---

# Page: Python Flow & Pipeline APIs

# Python Flow & Pipeline APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/fern/README.md](docs/fern/README.md)
- [docs/fern/docs.yml](docs/fern/docs.yml)
- [docs/fern/versions/9.2.yml](docs/fern/versions/9.2.yml)
- [docs/fern/versions/archives.yml](docs/fern/versions/archives.yml)
- [docs/index.mdx](docs/index.mdx)
- [docs/text/DS_API_Guide.mdx](docs/text/DS_API_Guide.mdx)
- [docs/text/DS_Archives.mdx](docs/text/DS_Archives.mdx)
- [docs/text/DS_service_maker_python.mdx](docs/text/DS_service_maker_python.mdx)
- [src/service-maker/sources/apps/cpp/deepstream_test5_app/README](src/service-maker/sources/apps/cpp/deepstream_test5_app/README)
- [src/service-maker/sources/apps/python/pipeline_api/deepstream_test1_app/dstest1_config_tegra.yaml](src/service-maker/sources/apps/python/pipeline_api/deepstream_test1_app/dstest1_config_tegra.yaml)
- [src/service-maker/sources/apps/python/pipeline_api/deepstream_test2_app/dstest2_config_tegra.yaml](src/service-maker/sources/apps/python/pipeline_api/deepstream_test2_app/dstest2_config_tegra.yaml)
- [src/service-maker/sources/apps/python/pipeline_api/deepstream_test3_app/dstest3_config_tegra.yaml](src/service-maker/sources/apps/python/pipeline_api/deepstream_test3_app/dstest3_config_tegra.yaml)
- [src/service-maker/sources/apps/python/pipeline_api/deepstream_test4_app/dstest4_config_tegra.yaml](src/service-maker/sources/apps/python/pipeline_api/deepstream_test4_app/dstest4_config_tegra.yaml)
- [src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/README](src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/README)
- [src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/test5_b16_dynamic_source_tegra.yaml](src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/test5_b16_dynamic_source_tegra.yaml)
- [src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/test5_b16_dynamic_source_with_enable_property_tegra.yaml](src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/test5_b16_dynamic_source_with_enable_property_tegra.yaml)
- [src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/test5_b2_tegra.yaml](src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/test5_b2_tegra.yaml)
- [src/utils/nvds_msgapi/kafka_protocol_adaptor/README](src/utils/nvds_msgapi/kafka_protocol_adaptor/README)
- [src/utils/nvds_msgapi/mqtt_protocol_adaptor/README](src/utils/nvds_msgapi/mqtt_protocol_adaptor/README)
- [src/utils/nvds_msgapi/redis_protocol_adaptor/README](src/utils/nvds_msgapi/redis_protocol_adaptor/README)

</details>



DeepStream Service Maker offers a Python package (`pyservicemaker`) tailored for Python developers, providing essential bindings for Pipeline APIs alongside high-level Flow APIs [docs/text/DS_service_maker_python.mdx:1-6](). Flow APIs are designed to quickly create common media processing and AI inference applications without requiring extensive GStreamer knowledge, while Pipeline APIs enable advanced developers to customize pipelines using declarative YAML configurations [docs/text/DS_service_maker_python.mdx:5-6]().

---

## 1. Overview of Python Service Maker

The Python SDK eliminates GStreamer boilerplate code while maintaining the performance of the underlying C++ Service Maker implementation [docs/text/DS_service_maker_python.mdx:5](). It supports reusable modules such as custom probes, sinks, and parsers that can be dynamically loaded into the execution graph [docs/text/DS_service_maker_python.mdx:21-23]().

### Flow API vs. Pipeline API Comparison

| Feature | Flow API | Pipeline API |
| :--- | :--- | :--- |
| **Construction** | Imperative, method chaining | Declarative, YAML-driven |
| **Best Use Case** | Dynamic pipeline building in code | Production configuration management |
| **Core Class** | `Pipeline` / `Flow` | YAML graph loader |
| **Linking** | Manual `.link()` calls | Automatic via `edges` mapping |

Sources: [docs/text/DS_service_maker_python.mdx:5-20]()

---

## 2. The Flow API

The Flow API allows for programmatic construction of pipelines by chaining element additions and links [docs/text/DS_service_maker_python.mdx:5-6]().

### Code-to-Entity Mapping: Flow Construction
This diagram maps natural language pipeline concepts to code entities within the `pyservicemaker` bindings.

"Flow API Pipeline Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_PIPE["PipelineCreation"]
        NL_ADD["ElementAddition"]
        NL_LINK["PadLinking"]
    end

    subgraph "CodeEntitySpace"
        CE_PIPE["Pipeline('deepstream-test')"]
        CE_ADD["Pipeline.add(type, name, **props)"]
        CE_LINK["Pipeline.link(src, sink)"]
    end

    NL_PIPE -.-> CE_PIPE
    NL_ADD -.-> CE_ADD
    NL_LINK -.-> CE_LINK
```
Sources: [docs/text/DS_service_maker_python.mdx:5-20]()

### Implementation Example
A typical Flow API implementation initializes the `Pipeline` object, adds elements with keyword arguments for configuration properties, and defines the data flow via `.link()` [docs/text/DS_service_maker_python.mdx:5-20]().

```python
from deepstream import Pipeline

pipeline = Pipeline("deepstream-test")
pipeline \
    .add("nvurisrcbin", "src", uri="file:///path/to/video.mp4") \
    .add("nvstreammux", "mux", batch_size=1, width=1280, height=720) \
    .add("nvinferbin", "infer", config_file_path="/path/to/config.txt") \
    .add("nvdsosdbin", "osd") \
    .add("nveglglessink", "sink")

pipeline.link("src", "mux").link("mux", "infer", "osd", "sink")
pipeline.start()
pipeline.wait()
```
Sources: [docs/text/DS_service_maker_python.mdx:5-20]()

---

## 3. The Pipeline API (YAML-Driven)

The Pipeline API uses a declarative YAML format to define nodes (elements) and edges (links) without requiring imperative code setup [src/service-maker/sources/apps/python/pipeline_api/deepstream_test2_app/dstest2_config_tegra.yaml:16-89]().

### YAML Configuration Structure
The YAML configuration file is organized under a `deepstream` root key, containing two primary blocks:
1.  `nodes`: A list of GStreamer elements defining their `type`, `name`, and optional `properties` [src/service-maker/sources/apps/python/pipeline_api/deepstream_test2_app/dstest2_config_tegra.yaml:17-76]().
2.  `edges`: A mapping defining how nodes are connected, supporting 1-to-1 links and 1-to-many branching (e.g., using a `tee` or array syntax) [src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/test5_b2_tegra.yaml:101-120]().

### Declarative-to-Code Mapping
This diagram maps declarative YAML constructs to Service Maker execution entities.

"YAML to Service Maker Execution"
```mermaid
graph TD
    subgraph "DeclarativeSpace"
        YAML_NODE["nodes: - type: nvinfer name: pgie"]
        YAML_PROP["properties: config-file-path"]
        YAML_EDGE["edges: pgie: [tracker, osd_counter]"]
    end

    subgraph "ServiceMakerCodeSpace"
        SM_LOAD["Pipeline(name, yaml_path)"]
        SM_FACTORY["Element Factory Engine"]
        SM_LINKER["Graph Linker"]
    end

    YAML_NODE --> SM_FACTORY
    YAML_PROP --> SM_FACTORY
    YAML_EDGE --> SM_LINKER
    SM_LOAD --> SM_FACTORY
```
Sources: [src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/test5_b2_tegra.yaml:18-120]()

### Advanced YAML Features
*   **Branching & Sinks**: Using a `tee` element, a single primary inference stream can be branched into multiple queues (e.g., streaming sink and cloud messaging) [src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/test5_b2_tegra.yaml:67-120]().
*   **Dynamic Element Control**: The `enable` property can be set to `false` to conditionally disable specific elements (such as `msgconv` or `msgbroker`) within the pipeline graph [src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/test5_b16_dynamic_source_with_enable_property_tegra.yaml:52-65]().
*   **Custom Probes**: Modular probing elements (such as `measure_latency_probe` or `sample_video_probe`) can be injected directly into node lists and referenced in edges [src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/test5_b2_tegra.yaml:93-100]().

Sources: [src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/test5_b16_dynamic_source_with_enable_property_tegra.yaml:52-65](), [src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/test5_b2_tegra.yaml:17-120]()

---

## 4. Python Sample Applications & YAML Configurations

The repository includes several sample applications leveraging the Pipeline and Flow APIs.

### Configuration Example (`dstest2_config_tegra.yaml`)
The following excerpt demonstrates defining multiple inference models (primary detector and secondary classifiers) alongside tracking and display sinks using the Pipeline API:

```yaml
deepstream:
  nodes:
  - type: filesrc
    name: filesrc
    properties:
      location: /opt/nvidia/deepstream/deepstream/samples/streams/sample_720p.h264
  - type: nvinfer
    name: pgie
    properties:
      config-file-path: /opt/nvidia/deepstream/deepstream/sources/apps/sample_apps/deepstream-test2/dstest2_pgie_config.yml
  - type: nvtracker
    name: nvtracker
    properties:
      ll-lib-file: /opt/nvidia/deepstream/deepstream/lib/libnvds_nvmultiobjecttracker.so
      ll-config-file: /opt/nvidia/deepstream/deepstream/samples/configs/deepstream-app/config_tracker_NvDCF_perf.yml
  edges:
    filesrc: h264parse
    nvv4l2decoder: nvstreammux
    nvstreammux: pgie
    pgie.src: nvtracker
```
Sources: [src/service-maker/sources/apps/python/pipeline_api/deepstream_test2_app/dstest2_config_tegra.yaml:16-84]()

---

## 5. Installation & Prerequisites

To use `pyservicemaker` and run Python Service Maker applications:

1.  **DeepStream SDK**: Ensure the DeepStream SDK is installed on your host or running inside an official DeepStream container [docs/text/DS_service_maker_python.mdx:7-10]().
2.  **Package Location**: The Service Maker Python package (`pyservicemaker`) is pre-installed globally at `/usr/local/lib/python3.12/dist-packages/pyservicemaker` [docs/text/DS_service_maker_python.mdx:7-10]().
3.  **Required Modules**: Reusable C++ and Python modules are built and installed during the core build process.

Sources: [docs/text/DS_service_maker_python.mdx:7-10]()

---

# Page: DeepStream Libraries (Python)

# DeepStream Libraries (Python)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepstream_libraries/README.md](deepstream_libraries/README.md)
- [deepstream_libraries/build/README.md](deepstream_libraries/build/README.md)
- [deepstream_libraries/build/pyproject.toml](deepstream_libraries/build/pyproject.toml)
- [docs/text/DS_C_Sample_Apps.mdx](docs/text/DS_C_Sample_Apps.mdx)
- [docs/text/DS_Libraries.mdx](docs/text/DS_Libraries.mdx)
- [docs/text/DS_Python_Sample_Apps.mdx](docs/text/DS_Python_Sample_Apps.mdx)
- [docs/text/DS_WSL2_FAQ.mdx](docs/text/DS_WSL2_FAQ.mdx)
- [docs/text/DS_on_WSL2.mdx](docs/text/DS_on_WSL2.mdx)
- [docs/text/DS_troubleshooting.mdx](docs/text/DS_troubleshooting.mdx)
- [skills/deepstream-audit-config/references/design_review.md](skills/deepstream-audit-config/references/design_review.md)
- [skills/deepstream-dev/references/docker_containers.md](skills/deepstream-dev/references/docker_containers.md)
- [skills/deepstream-dev/references/tracker_config.md](skills/deepstream-dev/references/tracker_config.md)
- [skills/deepstream-import-vision-model/references/model-zoo-media.md](skills/deepstream-import-vision-model/references/model-zoo-media.md)
- [skills/deepstream-inspect-stack/references/compatibility-matrix.md](skills/deepstream-inspect-stack/references/compatibility-matrix.md)
- [skills/deepstream-inspect-stack/references/known-good-setups.md](skills/deepstream-inspect-stack/references/known-good-setups.md)
- [skills/rtvi-cv-scaffold-vss-service/references/yolo26-deepstream.md](skills/rtvi-cv-scaffold-vss-service/references/yolo26-deepstream.md)

</details>



## Purpose and Scope

The `deepstream_libraries/` Python package bundles accelerated computer vision and multimedia building blocks—specifically **CV-CUDA**, **nvImageCodec**, and **PyNvVideoCodec**—into a unified Python ecosystem [deepstream_libraries/README.md:1-5](). This package enables Python developers to construct high-performance image processing, decoding, encoding, and inference pipelines with native GPU acceleration on Ubuntu 24.04 and CUDA 13.2 environments [deepstream_libraries/README.md:8-24]().

---

## 1. Core Components and Architecture

The `deepstream_libraries` suite unifies three primary NVIDIA native GPU-accelerated libraries under clean Python APIs:

*   **CV-CUDA (`cvcuda`)**: Provides GPU-accelerated image processing primitives (resize, color conversion, crop, etc.) operating directly on device tensors without host-device memory roundtrips.
*   **nvImageCodec (`nvidia.nvimgcodec`)**: High-throughput image decoding and encoding supporting JPEG, PNG, and other formats using hardware-accelerated codecs and CodeStream abstractions.
*   **PyNvVideoCodec**: Modern GPU-accelerated video decoding, encoding, and transcoding framework replacing legacy VideoProcessingFramework (VPF) wrappers [deepstream_libraries/README.md:133-135]().

```mermaid
graph TD
    subgraph "Input Source"
        A["InputFile/Bytes"]
    end
    subgraph "Decoding Layer"
        B["nvidia.nvimgcodec.Decoder"]
        C["CodeStream"]
    end
    subgraph "Processing Layer"
        D["cvcuda.as_tensor"]
        E["cvcuda.resize"]
        F["cvcuda.Stream"]
    end
    subgraph "Encoding/Output"
        G["nvidia.nvimgcodec.Encoder"]
        H["OutputImage"]
    end
    A --> C --> B --> D --> E --> F --> G --> H

    classDef default stroke:#000,fill:none;
```
Sources: [deepstream_libraries/README.md:83-113]()

---

## 2. System Requirements and Environment Setup

The package targets specific platform versions to guarantee ABI compatibility across TensorRT 10.16, CUDA 13.2, and NVIDIA Driver 595.58.03 [deepstream_libraries/README.md:16-24]().

| Dependency | Version / Target |
| :--- | :--- |
| **Operating System** | Ubuntu 24.04 (Noble Numbat) [deepstream_libraries/README.md:10-11]() |
| **Python** | Python `>=3.12,<3.15` [deepstream_libraries/README.md:13-14]() |
| **CUDA Toolkit** | CUDA 13.2 [deepstream_libraries/README.md:16-17]() |
| **NVIDIA Driver** | Driver 595.58.03 [deepstream_libraries/README.md:19-20]() |
| **TensorRT** | TensorRT 10.16.0.72 [deepstream_libraries/README.md:22-23]() |

### Environment Provisioning Steps

To provision the workspace, clone the repository, install system packages via `scripts/install_sys_pkgs.sh`, populate sample data, and configure a Python virtual environment [deepstream_libraries/README.md:25-61]():

```bash
git clone https://github.com/NVIDIA/DeepStream.git
cd deepstream/deepstream_libraries
sudo sh scripts/install_sys_pkgs.sh
sh scripts/download_data.sh
python3 -m venv deepstream_libraries_env
source deepstream_libraries_env/bin/activate
sh scripts/install_python_pkgs.sh
```

Sources: [deepstream_libraries/README.md:25-61]()

---

## 3. Wheel Building & Packaging Pipeline

The packaging workflow is automated via `build_package.sh`, which manages Poetry metadata compilation, temporary build directories, and wheel tag retagging [deepstream_libraries/build/build_package.sh:1-76]().

```mermaid
graph TD
    subgraph "Build Script"
        A["build_package.sh"] --> B["mktemp -d"]
        B --> C["poetry version"]
        C --> D["poetry build"]
        D --> E["python -m wheel tags"]
        E --> F["Retagged Wheel Output"]
    end

    classDef default stroke:#000,fill:none;
```
Sources: [deepstream_libraries/build/build_package.sh:18-76]()

### Packaging Execution Details

The script validates package parameters, injects the root `README.md` into the distribution folder, compiles the package with Poetry, and enforces the requested `WHEEL_TAG` (defaulting to `cp312-cp312-linux_x86_64`) [deepstream_libraries/build/build_package.sh:16-76]().

```bash
# Build custom wheel package targeting artifacts/
bash deepstream_libraries/build/build_package.sh ./artifacts 1.4
```
Sources: [deepstream_libraries/build/build_package.sh:19-21]()

---

## 4. API Usage & Data Flow

The following reference implementation illustrates decoding an image stream via `nvimgcodec`, wrapping it into a device tensor via `cvcuda.as_tensor()`, performing a resized transform using `cvcuda.resize()`, and encoding the output [deepstream_libraries/README.md:74-113]():

```python
import cvcuda
from nvidia import nvimgcodec

# Initialize Decoder and decode stream
decoder = nvimgcodec.Decoder()
with open("path/to/image.jpg", "rb") as f:
    image_bytes = f.read()
code_stream = nvimgcodec.CodeStream(image_bytes)
inputImage = decoder.decode(code_stream)

# Wrap image in CV-CUDA tensor
nvcvInputTensor = cvcuda.as_tensor(inputImage, "HWC")

# Align dimensions to 32-byte boundaries for codec compatibility
output_width, output_height, alignment = 320, 240, 32
aligned_width = ((output_width + alignment - 1) // alignment) * alignment
aligned_height = ((output_height + alignment - 1) // alignment) * alignment

# Execute GPU Resize
cvcuda_stream = cvcuda.Stream()
with cvcuda_stream:
    nvcvResizeTensor = cvcuda.resize(
        nvcvInputTensor,
        (aligned_height, aligned_width, 3),
        cvcuda.Interp.CUBIC
    )

# Encode and write output image
encoder = nvimgcodec.Encoder()
encoder.write(
    "output.jpg",
    nvimgcodec.as_image(nvcvResizeTensor.cuda(), cuda_stream=cvcuda_stream.handle)
)
```
Sources: [deepstream_libraries/README.md:83-113]()

---

## 5. Sample Applications Catalog

The `deepstream_libraries` package provides reference applications demonstrating end-to-end integration across computer vision tasks [deepstream_libraries/README.md:115-125]():

| Application | Description |
| :--- | :--- |
| **Classification** | CUDA-accelerated image and video classification pipeline integrating PyTorch or TensorRT [deepstream_libraries/README.md:118-118]() |
| **Object-Detection** | GPU-accelerated object detection leveraging CV-CUDA alongside TensorFlow or TensorRT [deepstream_libraries/README.md:119-119]() |
| **Segmentation** | GPU-accelerated semantic segmentation utilizing CV-CUDA with PyTorch or TensorRT [deepstream_libraries/README.md:120-120]() |
| **Resize-Image** | Decodes, resizes, and encodes images using `cvcuda` and `nvImageCodec` Python APIs [deepstream_libraries/README.md:121-121]() |
| **Decode-Video** | Decodes encoded bitstreams via `PyNvVideoCodec` decode APIs [deepstream_libraries/README.md:122-122]() |
| **Encode-Video** | Encodes raw YUV files using `PyNvVideoCodec` encode APIs [deepstream_libraries/README.md:123-123]() |
| **Transcode-Video** | Transcodes video files leveraging `PyNvVideoCodec` APIs [deepstream_libraries/README.md:124-124]() |

Sources: [deepstream_libraries/README.md:115-125]()

---

## 6. Legacy Compatibility Layer

To facilitate migration from older codebases, a compatibility module (`common/nvcv.py`) is bundled. This module maps legacy `nvcv` namespace calls directly to equivalent modern `cvcuda` functionality [deepstream_libraries/README.md:135-135]().

Sources: [deepstream_libraries/README.md:133-135]()

---

# Page: Sample & Reference Applications

# Sample & Reference Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [scripts/print_env.sh](scripts/print_env.sh)
- [src/README.md](src/README.md)
- [src/apps/reference_apps/README.md](src/apps/reference_apps/README.md)
- [src/apps/sample_apps/README.md](src/apps/sample_apps/README.md)
- [src/apps/sample_apps/deepstream-infer-tensor-meta-test/README](src/apps/sample_apps/deepstream-infer-tensor-meta-test/README)
- [src/apps/tao_apps/README.md](src/apps/tao_apps/README.md)
- [src/apps/tao_apps/apps/tao_others/deepstream-mdx-perception-app/README.md](src/apps/tao_apps/apps/tao_others/deepstream-mdx-perception-app/README.md)
- [src/apps/tao_apps/apps/tao_others/deepstream-nvocdr-app/README.md](src/apps/tao_apps/apps/tao_others/deepstream-nvocdr-app/README.md)
- [src/gst-plugins/README.md](src/gst-plugins/README.md)
- [src/service-maker/README.md](src/service-maker/README.md)
- [src/utils/README.md](src/utils/README.md)
- [src/utils/ds3d/README.md](src/utils/ds3d/README.md)

</details>



This section provides a high-level overview of the sample and reference applications included in the DeepStream SDK 9.2. These applications serve as the primary entry points for developers to understand pipeline construction, metadata handling, and the integration of advanced AI models.

DeepStream applications are broadly categorized into core tutorials for foundational learning, specialized reference apps for advanced use cases (such as 3D sensing and IPC), and TAO-specific applications for deploying pre-trained NVIDIA models.

### Application Categories Overview

The codebase organizes applications based on their complexity and target technology stack:

| Category | Location | Purpose |
|---|---|---|
| **Core Tutorial Apps** | `src/apps/sample_apps/` | Foundational GStreamer-based pipelines (Test1-Test5). |
| **Triton Sample Apps** | `src/apps/sample_apps/` | Applications leveraging `nvinferserver` for multi-framework inference. |
| **TAO Model Apps** | `src/apps/tao_apps/` | Integration of TAO Toolkit models (e.g., PeopleNet, BodyPose3D). |
| **Advanced Reference Applications** | `src/apps/reference_apps/` | Complex features like 3D tracking, VLM integration, and Anomaly Detection. |

**Sources:** [src/README.md:28-52](), [src/apps/sample_apps/README.md:47-128]()

---

### Core Tutorial Sample Apps

The core tutorial applications provide a progressive learning path, starting from a simple single-stream detector to a production-grade multi-stream application with cloud connectivity.

*   **Test 1-3:** Covers basic decoding, primary inference (`nvinfer`), secondary classification, and multi-stream handling via `uridecodebin` [src/apps/sample_apps/README.md:51-56]().
*   **Test 4-5:** Introduces cloud messaging via `nvmsgbroker` (Kafka/MQTT) and advanced configurations including RTSP output [src/apps/sample_apps/README.md:57-58]().
*   **Metadata & Analytics:** Specialized tests for accessing raw tensor metadata (`deepstream-infer-tensor-meta-test`) and spatial analytics (`deepstream-nvdsanalytics-test`) [src/apps/sample_apps/README.md:64-87]().

For implementation details and configuration patterns, see **[Core Tutorial Sample Apps](#4.1)**.

**Sources:** [src/apps/sample_apps/README.md:49-59](), [src/apps/sample_apps/deepstream-infer-tensor-meta-test/README:59-64]()

---

### Triton Inference Server Sample Apps

These applications demonstrate how to use the `gst-nvinferserver` plugin to perform inference using the NVIDIA Triton Inference Server. This allows for the use of models from multiple frameworks (TensorRT, ONNX, TensorFlow, PyTorch) within a DeepStream pipeline.

*   **TritonOnnxYolo:** Demonstrates a custom library (`libnvdstriton_custom_impl_yolo.so`) for parsing dynamic-sized output tensors from ONNX YOLOv3 models [src/apps/sample_apps/README.md:127]().
*   **TritonBackendEnsemble:** Shows a custom Triton C++ backend that interacts with DeepStream stream IDs for ensemble model execution [src/apps/sample_apps/README.md:126]().

For details on Triton container setup and gRPC vs C-API modes, see **[Triton Inference Server Sample Apps](#4.2)**.

**Sources:** [src/apps/sample_apps/README.md:117-128](), [src/apps/sample_apps/deepstream-infer-tensor-meta-test/README:46-54]()

---

### TAO Toolkit Model Apps

The TAO applications are optimized for deploying high-accuracy pre-trained models from the NVIDIA TAO Toolkit. These apps include specialized post-processing for various model architectures.

*   **Detection & Segmentation:** Support for `PeopleNet Transformer`, `CitySemSegFormer`, and `Mask2Former` [src/apps/tao_apps/README.md:52]().
*   **Specialized Perception:** Includes `BodyPose3DNet`, `OCRNet` for text recognition, and `ReIdentificationNet` for person/retail item re-identification [src/apps/tao_apps/README.md:35-42]().

For model download scripts and `nvinfer` configuration files, see **[TAO Toolkit Model Apps](#4.3)**.

**Sources:** [src/apps/tao_apps/README.md:18-57](), [src/apps/tao_apps/apps/tao_others/deepstream-mdx-perception-app/README.md:19-35]()

---

### Advanced Reference Applications

Reference applications demonstrate complex system-level features and cutting-edge AI integrations that go beyond standard object detection.

*   **3D Tracking:** Single-view and multi-view 3D tracking for human model reconstruction and calibrated camera networks [src/apps/reference_apps/README.md:36-40]().
*   **MaskTracker:** Multi-object tracking and segmentation using the Segment Anything Model 2 (SAM2) [src/apps/reference_apps/README.md:33-35]().
*   **VLM Integration:** A dedicated plugin for Vision-Language Models (VLM) using `vLLM` for real-time video understanding [src/apps/reference_apps/README.md:52-53]().
*   **System Utilities:** Runtime source addition/deletion and IPC-based buffer sharing between independent pipelines [src/apps/reference_apps/README.md:31-32](), [src/apps/reference_apps/README.md:48-49]().

For architecture diagrams and advanced configuration, see **[Advanced Reference Applications](#4.4)**.

**Sources:** [src/apps/reference_apps/README.md:28-53]()

---

### Application to Code Mapping

Diagram: "Core and Reference App Structure"
```mermaid
graph TD
    subgraph "ApplicationLayer"
        deepstream-app["deepstream-app"] -->|"Uses"| libnvdsgst_helper.so["libnvdsgst_helper.so"]
        deepstream-test5["deepstream-test5"] -->|"Uses"| nvmsgbroker["libnvds_msgbroker.so"]
        deepstream-masktracker["deepstream-masktracker"] -->|"Uses"| nvmultiobjecttracker["nvmultiobjecttracker"]
    end

    subgraph "CodeEntitySpace"
        libnvdsgst_helper.so --- src/utils/nvstreammux/
        nvmsgbroker --- src/utils/nvmsgbroker/
        nvmultiobjecttracker --- src/utils/nvmultiobjecttracker/
    end
```
**Sources:** [src/utils/README.md:40-52](), [src/apps/sample_apps/README.md:53-58](), [src/apps/reference_apps/README.md:33-35]()

Diagram: "TAO and Triton Integration Mapping"
```mermaid
graph LR
    subgraph "TAOApps"
        ds-tao-detection["ds-tao-detection"] -->|"Configures"| nvinfer["gst-nvinfer"]
        ds-tao-segmentation["ds-tao-segmentation"] -->|"Parses"| nvdsinfer_custombboxparser_tao.cpp["post_processor/nvdsinfer_custombboxparser_tao.cpp"]
    end

    subgraph "TritonSamples"
        TritonOnnxYolo["TritonOnnxYolo"] -->|"Implements"| libnvdstriton_custom_impl_yolo.so["libnvdstriton_custom_impl_yolo.so"]
        TritonBackendEnsemble["TritonBackendEnsemble"] -->|"Implements"| libnvdstriton_custom_impl_ensemble.so["libnvdstriton_custom_impl_ensemble.so"]
    end

    subgraph "InferenceLibraries"
        nvinfer --- src/utils/nvdsinfer/
        nvinferserver["gst-nvinferserver"] --- src/utils/nvdsinferserver/
    end
```
**Sources:** [src/apps/tao_apps/README.md:52-57](), [src/apps/sample_apps/README.md:117-128](), [src/utils/README.md:30-35]()

---

# Page: Core Tutorial Sample Apps

# Core Tutorial Sample Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/text/DS_C_Sample_Apps.mdx](docs/text/DS_C_Sample_Apps.mdx)
- [docs/text/DS_Libraries.mdx](docs/text/DS_Libraries.mdx)
- [docs/text/DS_Python_Sample_Apps.mdx](docs/text/DS_Python_Sample_Apps.mdx)
- [docs/text/DS_WSL2_FAQ.mdx](docs/text/DS_WSL2_FAQ.mdx)
- [docs/text/DS_on_WSL2.mdx](docs/text/DS_on_WSL2.mdx)
- [docs/text/DS_troubleshooting.mdx](docs/text/DS_troubleshooting.mdx)
- [src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds](src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds)
- [src/apps/sample_apps/deepstream-server/README](src/apps/sample_apps/deepstream-server/README)
- [src/apps/sample_apps/deepstream-test4/README](src/apps/sample_apps/deepstream-test4/README)
- [src/apps/sample_apps/deepstream-test5/README](src/apps/sample_apps/deepstream-test5/README)
- [src/gst-plugins/gst-dsexample-cuda/README](src/gst-plugins/gst-dsexample-cuda/README)
- [src/gst-plugins/gst-dsexample/README](src/gst-plugins/gst-dsexample/README)
- [src/gst-plugins/gst-nvdsudp/README](src/gst-plugins/gst-nvdsudp/README)
- [src/gst-plugins/gst-nvinfer/README](src/gst-plugins/gst-nvinfer/README)
- [src/service-maker/sources/apps/cpp/deepstream_3d_action_recognition_app/README](src/service-maker/sources/apps/cpp/deepstream_3d_action_recognition_app/README)
- [src/service-maker/sources/apps/cpp/deepstream_sr_test_app/README](src/service-maker/sources/apps/cpp/deepstream_sr_test_app/README)
- [src/service-maker/sources/apps/cpp/deepstream_test4_app/README](src/service-maker/sources/apps/cpp/deepstream_test4_app/README)
- [src/service-maker/sources/apps/python/flow_api/deepstream_3d_action_recognition_app/README](src/service-maker/sources/apps/python/flow_api/deepstream_3d_action_recognition_app/README)

</details>



This section covers the core tutorial and reference sample applications provided in the DeepStream SDK (`deepstream-test1` through `deepstream-test5`, as well as `deepstream-app`). These sample applications illustrate standard GStreamer pipeline patterns, configuration file paradigms, hierarchical metadata access, cloud messaging integration, multi-stream handling, RTSP output generation, and specialized analytics via `nvdsanalytics`.

Sources: [docs/text/DS_C_Sample_Apps.mdx:13-17](), [docs/text/DS_Python_Sample_Apps.mdx:17-37]()

---

## Tutorial Application Progression (`deepstream-test1` to `deepstream-test5`)

The DeepStream SDK provides a progressive series of C/C++ and Python reference applications that guide developers from basic single-stream processing to complex multi-stream analytics and cloud connectivity.

| Application | Description & Pipeline Flow | Key Elements & Bindings |
| :--- | :--- | :--- |
| **deepstream-test1** | Processes a single H.264 stream: `filesrc` → decode → `nvstreammux` → `nvinfer` (primary detector) → `nvdsosd` → renderer `[docs/text/DS_C_Sample_Apps.mdx:13-13]()` | Uses ResNet-10 detector (`resnet18_trafficcamnet_pruned.onnx`) `[docs/text/DS_C_Sample_Apps.mdx:13-13]()`. |
| **deepstream-test2** | Adds object tracking and secondary classifiers: `filesrc` → decode → `nvstreammux` → `nvinfer` (PGIE) → `nvtracker` → `nvinfer` (SGIE classifiers) → `nvdsosd` → renderer `[docs/text/DS_C_Sample_Apps.mdx:14-14]()` | Integrates vehicle make and type classifier models (`resnet18_vehiclemakenet_pruned.onnx`, `resnet18_vehicletypenet_pruned.onnx`) `[docs/text/DS_C_Sample_Apps.mdx:14-14]`. |
| **deepstream-test3** | Demonstrates multi-source handling using `uridecodebin` and batching with `Gst-nvstreammux` `[docs/text/DS_C_Sample_Apps.mdx:15-15]()` | Accepts any GStreamer-supported container format/codec across multiple URIs `[docs/text/DS_C_Sample_Apps.mdx:15-15]()`. |
| **deepstream-test4** | Introduces cloud messaging via `Gst-nvmsgconv` and `Gst-nvmsgbroker` plugins to transmit `NVDS_META_EVENT_MSG` metadata `[docs/text/DS_C_Sample_Apps.mdx:16-16]()` | Attaches event metadata for vehicles and persons, supporting custom copy/free extensions `[docs/text/DS_C_Sample_Apps.mdx:16-16]()`. |
| **deepstream-test5** | Advanced reference architecture building on `deepstream-app` for multi-stream RTSP/file pipelines with RTCP synchronization and protocol adaptor configuration `[docs/text/DS_C_Sample_Apps.mdx:17-17]()` | Translates Gst Buffer PTS to UTC timestamps using `test5_rtcp_sender_report_callback()` `[docs/text/DS_C_Sample_Apps.mdx:17-17]()`. |

Sources: [docs/text/DS_C_Sample_Apps.mdx:13-17](), [docs/text/DS_Python_Sample_Apps.mdx:17-37]()

---

## Metadata Access and Customization

DeepStream attaches inference outputs, tracking IDs, and custom user data to the `GstBuffer` passing through the pipeline via a hierarchical metadata structure (`NvDsBatchMeta`, `NvDsFrameMeta`, `NvDsObjectMeta`, and `NvDsUserMeta`).

### Pipeline Metadata Flow Diagram

Title: "Metadata Flow and Code Entity Mapping"
```mermaid
graph TD
    subgraph "GStreamer Pipeline Elements"
        SRC[""filesrc / uridecodebin""] --> MUX[""Gst-nvstreammux""]
        MUX --> PGIE[""nvinfer (PGIE)""]
        PGIE --> TRACKER[""nvtracker""]
        TRACKER --> OSD[""nvdsosd""]
        OSD --> SINK[""nveglglessink / filesink""]
    end

    subgraph "Code Entity Space & Probes"
        PROBE_SRC[""nvinfer_src_pad_buffer_probe()""]
        PROBE_OSD[""osd_sink_pad_buffer_probe()""]
        META_STRUCT[""NvDsBatchMeta / NvDsUserMeta""]
    end

    PGIE -- "attaches custom payload" --> PROBE_SRC
    PROBE_SRC -- "adds user meta" --> META_STRUCT
    META_STRUCT -- "extracts & inspects data" --> PROBE_OSD
    PROBE_OSD --> OSD
```

Sources: [docs/text/DS_Python_Sample_Apps.mdx:77-85](), [docs/text/DS_C_Sample_Apps.mdx:24-26]()

---

## Cloud Messaging and Smart Recording (`test4` & `test5`)

The `deepstream-test4` and `deepstream-test5` applications demonstrate how edge intelligence is bridged to cloud telemetry platforms using protocol adaptors (`libnvds_kafka_proto.so`, `libnvds_azure_proto.so`, `libnvds_amqp_proto.so`, `libnvds_redis_proto.so`) `[src/apps/sample_apps/deepstream-test4/README:86-89]`.

### Protocol Adaptor Integration Table

| Protocol / Backend | Adaptor Library | Connection String Format / CLI Option |
| :--- | :--- | :--- |
| **Kafka** | `libnvds_kafka_proto.so` `[src/apps/sample_apps/deepstream-test4/README:86-86]()` | `--conn-str="host;port"` or `cfg_kafka.txt` `[src/apps/sample_apps/deepstream-test4/README:93-93]()` |
| **Azure IoT Hub** | `libnvds_azure_proto.so` `[src/apps/sample_apps/deepstream-test4/README:87-87]()` | `--conn-str="HostName=<hub>;DeviceId=<id>;SharedAccessKey=<key>"` `[src/apps/sample_apps/deepstream-test4/README:92-92]()` |
| **AMQP (RabbitMQ)** | `libnvds_amqp_proto.so` `[src/apps/sample_apps/deepstream-test4/README:88-88]()` | `--conn-str="host;port;username;password"` `[src/apps/sample_apps/deepstream-test4/README:94-94]()` |
| **Redis** | `libnvds_redis_proto.so` `[src/apps/sample_apps/deepstream-test4/README:89-89]()` | `--conn-str="host;port"` `[src/apps/sample_apps/deepstream-test4/README:95-95]()` |

Sources: [src/apps/sample_apps/deepstream-test4/README:86-95](), [src/apps/sample_apps/deepstream-test5/README:58-91]()

---

## Specialized Analytics: `nvdsanalytics` Test App

The `deepstream-nvdsanalytics-test` reference application illustrates how to configure spatial analytics features such as line crossing, region-of-interest (ROI) filtering, overcrowding detection, and object direction checking `[docs/text/DS_Python_Sample_Apps.mdx:28-28]()`. The application links against core helper libraries and compiles custom metadata parsers defined in `deepstream_nvdsanalytics_meta.cpp` `[src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds:93-94]()`.

### Analytics Pipeline Architecture Diagram

Title: "Analytics Pipeline and Code Entity Mapping"
```mermaid
graph LR
    subgraph "Source & Muxing"
        SRC[""nvurisrcbin / filesrc""] --> MUX[""Gst-nvstreammux""]
    end

    subgraph "Inference & Tracking"
        MUX --> PGIE[""Gst-nvinfer (PGIE)""]
        PGIE --> TRACKER[""Gst-nvtracker (NvDCF/IOU)""]
    end

    subgraph "Analytics & Output"
        TRACKER --> ANALYTICS[""Gst-nvdsanalytics (libnvds_analytics.so)""]
        ANALYTICS --> TILER[""Gst-nvmultistreamtiler""]
        TILER --> OSD[""Gst-nvdsosd""]
        OSD --> SINK[""nveglglessink""]
    end

    subgraph "Code Entities & Config"
        CFG[""config_nvdsanalytics.txt""] -.-> ANALYTICS
        META[""deepstream_nvdsanalytics_meta.cpp""] -.-> ANALYTICS
    end
```

Sources: [src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds:53-97](), [docs/text/DS_Python_Sample_Apps.mdx:28-28]()

---

## Reference Application: `deepstream-app` and Configuration Files

The `deepstream-app` utility is a highly configurable reference application driven entirely by text (`.txt`) or YAML (`.yml`) configuration files located under `samples/configs/deepstream-app/` `[docs/text/DS_sample_configs_streams.mdx:11-13]()`. Its source implementation relies on core parsers defined in `deepstream_app_config_parser.c` and main control flow in `deepstream_app.c` `[src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds:47-47]()`.

### Key Configuration Groups in `deepstream-app`
*   `[application]`: Defines overall run parameters, enable-perf-measurement, and input data paths.
*   `[tiled-display]`: Configures the layout dimensions for batched multi-stream grid rendering.
*   `[source0]` to `[sourceN]`: Specifies input types (URI, RTSP, camera, USB, CSI) and decoder settings.
*   `[streammux]`: Controls batch size, buffer timeout (`batched-push-timeout`), and target resolution.
*   `[primary-gie]` and `[secondary-gie*]`: Configures detector and classifier inference engines (`nvinfer` or `nvinferserver`) `[docs/text/DS_sample_configs_streams.mdx:24-27]()`.
*   `[tracker]`: Sets tracker algorithm parameters (NvDCF, IOU, NvSORT, NvDeepSORT) `[docs/text/DS_sample_configs_streams.mdx:28-33]()`.
*   `[sink0]` to `[sinkN]`: Configures display outputs, RTSP streaming servers, file recording sinks, or message broker sinks.

Sources: [src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds:47-47](), [docs/text/DS_C_Sample_Apps.mdx:21-21]()

---

# Page: Triton Inference Server Sample Apps

# Triton Inference Server Sample Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [includes/gstnvdsbufferpool.h](includes/gstnvdsbufferpool.h)
- [includes/nvdsinferserver_config.proto](includes/nvdsinferserver_config.proto)
- [includes/nvdsinferserver_plugin.proto](includes/nvdsinferserver_plugin.proto)
- [src/apps/sample_apps/TritonBackendEnsemble/Makefile](src/apps/sample_apps/TritonBackendEnsemble/Makefile)
- [src/apps/sample_apps/TritonBackendEnsemble/config_infer_primary.txt](src/apps/sample_apps/TritonBackendEnsemble/config_infer_primary.txt)
- [src/apps/sample_apps/TritonBackendEnsemble/config_infer_secondary_ensemble.txt](src/apps/sample_apps/TritonBackendEnsemble/config_infer_secondary_ensemble.txt)
- [src/apps/sample_apps/TritonBackendEnsemble/deepstream_app_config_triton_backend_ensemble.txt](src/apps/sample_apps/TritonBackendEnsemble/deepstream_app_config_triton_backend_ensemble.txt)
- [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/CMakeLists.txt](src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/CMakeLists.txt)
- [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/cmake/TutorialRecommendedBackendConfig.cmake.in](src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/cmake/TutorialRecommendedBackendConfig.cmake.in)
- [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/src/libtriton_recommended.ldscript](src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/src/libtriton_recommended.ldscript)
- [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/src/recommended.cc](src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/src/recommended.cc)
- [src/apps/sample_apps/TritonBackendEnsemble/nvdsinferserver_custom_impl_ensemble/Makefile](src/apps/sample_apps/TritonBackendEnsemble/nvdsinferserver_custom_impl_ensemble/Makefile)
- [src/apps/sample_apps/TritonOnnxYolo/Makefile](src/apps/sample_apps/TritonOnnxYolo/Makefile)
- [src/apps/sample_apps/TritonOnnxYolo/config_nvinfer.txt](src/apps/sample_apps/TritonOnnxYolo/config_nvinfer.txt)
- [src/apps/sample_apps/TritonOnnxYolo/nvdsinfer_custom_impl_yolo/Makefile](src/apps/sample_apps/TritonOnnxYolo/nvdsinfer_custom_impl_yolo/Makefile)
- [src/apps/sample_apps/TritonOnnxYolo/nvdsinfer_custom_impl_yolo/nvdsinfer_custom_impl_yolo.cpp](src/apps/sample_apps/TritonOnnxYolo/nvdsinfer_custom_impl_yolo/nvdsinfer_custom_impl_yolo.cpp)
- [src/apps/sample_apps/TritonOnnxYolo/triton_model_repo/yolov3-10_onnx/config.pbtxt](src/apps/sample_apps/TritonOnnxYolo/triton_model_repo/yolov3-10_onnx/config.pbtxt)
- [src/apps/sample_apps/deepstream-3d-action-recognition/triton_model_repo/resnet18_2d_rgb/config.pbtxt](src/apps/sample_apps/deepstream-3d-action-recognition/triton_model_repo/resnet18_2d_rgb/config.pbtxt)
- [src/apps/sample_apps/deepstream-3d-action-recognition/triton_model_repo/resnet18_3d_rgb/config.pbtxt](src/apps/sample_apps/deepstream-3d-action-recognition/triton_model_repo/resnet18_3d_rgb/config.pbtxt)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/model_config_files/config_triton_bev_fusion_infer_grpc.pbtxt](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/model_config_files/config_triton_bev_fusion_infer_grpc.pbtxt)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/python/triton_lmm/triton_model_repo/bevfusion/config.pbtxt](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/python/triton_lmm/triton_model_repo/bevfusion/config.pbtxt)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/models/v2xfusion/config.pbtxt](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/models/v2xfusion/config.pbtxt)
- [src/apps/sample_apps/deepstream-lidar-inference-app/tritonserver/models/pointpillars/config.pbtxt](src/apps/sample_apps/deepstream-lidar-inference-app/tritonserver/models/pointpillars/config.pbtxt)
- [src/apps/tao_apps/models/peoplenet/config.pbtxt](src/apps/tao_apps/models/peoplenet/config.pbtxt)
- [src/utils/nvdsinferserver/libnvds_infer_server.export](src/utils/nvdsinferserver/libnvds_infer_server.export)

</details>



The DeepStream SDK provides specialized sample applications to demonstrate integration with the **NVIDIA Triton Inference Server**. These samples utilize the `nvinferserver` GStreamer plugin, which acts as a Triton client, allowing DeepStream to execute inference on various frameworks (TensorRT, ONNX Runtime, PyTorch, TensorFlow) using either a local C-API or a remote gRPC connection.

---

## TritonOnnxYolo: Dynamic Tensors and Custom Parsing

The `TritonOnnxYolo` sample demonstrates how to deploy an ONNX-based YOLOv3 model using Triton within a DeepStream pipeline. It delegates custom processes using subdirectories such as `nvdsinferserver_custom_impl_yolo` and `nvdsinfer_custom_impl_yolo` [src/apps/sample_apps/TritonOnnxYolo/Makefile:21-22]().

### Key Components
*   **Custom Processor & Configuration**: The Gst-nvinfer/nvinferserver configuration defines network parameters like `onnx-file`, `model-engine-file`, and parses bounding boxes via `NvDsInferParseCustomYoloOriginal` [src/apps/sample_apps/TritonOnnxYolo/config_nvinfer.txt:24-51]().
*   **Model Layout**: The underlying model expects specific blob names and scaling settings defined in `src/apps/sample_apps/TritonOnnxYolo/config_nvinfer.txt:49-51]().
*   **Compilation**: The custom parser library `libnvdsinfer_custom_impl_yolo.so` is built using `src/apps/sample_apps/TritonOnnxYolo/nvdsinfer_custom_impl_yolo/Makefile` [src/apps/sample_apps/TritonOnnxYolo/nvdsinfer_custom_impl_yolo/Makefile:47-58]() and links against DeepStream helper and inference utility libraries [src/apps/sample_apps/TritonOnnxYolo/nvdsinfer_custom_impl_yolo/Makefile:39-44]().

### Data Flow: Triton YOLO Implementation
The following diagram maps the logical inference flow to code entities in the custom implementation.

```mermaid
graph TD
    subgraph "Gst-nvinferserver Plugin"
        A["Buffer_Input"] --> B["NvDsInferParseCustomYoloOriginal"]
    end

    subgraph "Custom Implementation"
        B --> C["findLayer(yolonms_layer_1/ExpandDims_1:0)"]
        C --> D["Manual_NMS_And_Box_Scaling"]
        D --> E["objectList.emplace_back"]
    end

    subgraph "Triton Inference Server"
        E --> F["ONNX_Runtime_Backend"]
    end
```
**Sources:** [src/apps/sample_apps/TritonOnnxYolo/Makefile:21-22](), [src/apps/sample_apps/TritonOnnxYolo/config_nvinfer.txt:24-51](), [src/apps/sample_apps/TritonOnnxYolo/nvdsinfer_custom_impl_yolo/Makefile:39-58]()

---

## TritonBackendEnsemble: Custom C++ Backends

The `TritonBackendEnsemble` sample demonstrates a pipeline where a Triton **Ensemble Model** is used as a Secondary GIE (SGIE) alongside a Primary GIE detector [src/apps/sample_apps/TritonBackendEnsemble/deepstream_app_config_triton_backend_ensemble.txt:131-174]().

### System Architecture
The application layout is configured via `deepstream_app_config_triton_backend_ensemble.txt`, which sets up tiled displays, multi-uri sources, and secondary inference modules [src/apps/sample_apps/TritonBackendEnsemble/deepstream_app_config_triton_backend_ensemble.txt:21-174]().

| Component | Role | Entity / File |
| :--- | :--- | :--- |
| **Primary GIE** | Detector (Plugin-type 1) | `config_infer_primary.txt` [src/apps/sample_apps/TritonBackendEnsemble/deepstream_app_config_triton_backend_ensemble.txt:131-146]() |
| **Secondary GIE** | Triton Ensemble Model | `config_infer_secondary_ensemble.txt` [src/apps/sample_apps/TritonBackendEnsemble/deepstream_app_config_triton_backend_ensemble.txt:163-174]() |
| **Custom Backend Subdir** | Backend Makefile compilation | `nvdsinferserver_custom_impl_ensemble` [src/apps/sample_apps/TritonBackendEnsemble/Makefile:1-26]() |

**Sources:** [src/apps/sample_apps/TritonBackendEnsemble/deepstream_app_config_triton_backend_ensemble.txt:21-174](), [src/apps/sample_apps/TritonBackendEnsemble/Makefile:1-26]()

---

## Inference Modes: C-API vs. gRPC

DeepStream supports two primary communication modes with Triton, configured via the `nvinferserver` configuration file (`config_infer_primary.txt`).

### 1. Native C-API (Local)
In this mode, Triton is loaded as a shared library within the DeepStream process, leveraging exported functions such as `createInferTritonSimpleContext` and `NvDsTritonServerInit` [src/utils/nvdsinferserver/libnvds_infer_server.export:18-19]().
*   **Configuration**: Utilizes the `model_repo` block specifying the root directory and strict model configuration [src/apps/sample_apps/TritonBackendEnsemble/config_infer_primary.txt:34-37]().

### 2. gRPC (Remote)
DeepStream acts as a gRPC client using entrypoints like `createInferTritonGrpcContext` [src/utils/nvdsinferserver/libnvds_infer_server.export:24]().
*   **Configuration**: Enables the `grpc` block with a target URL [src/apps/sample_apps/TritonBackendEnsemble/config_infer_primary.txt:43-45]().

**C-API vs gRPC Configuration Comparison**
```mermaid
graph LR
    subgraph "DeepStream App (nvinferserver)"
        CFG["config_infer_primary.txt"]
    end

    subgraph "C-API Mode"
        CFG -- "model_repo { root: 'triton_model_repo' }" --> LIB["libtritonserver.so"]
        LIB --> REPO["Local Model Repository"]
    end

    subgraph "gRPC Mode"
        CFG -- "grpc { url: 'localhost:8001' }" --> NET["Network Layer"]
        NET --> SRV["Remote Triton Server"]
    end
```
**Sources:** [src/apps/sample_apps/TritonBackendEnsemble/config_infer_primary.txt:28-46](), [src/utils/nvdsinferserver/libnvds_infer_server.export:16-24]()

---

## Custom C++ Triton Backend Implementation

Custom Triton backends like `triton-recommended-backend` are built using `CMakeLists.txt` via FetchContent for `repo-common`, `repo-core`, and `repo-backend` [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/CMakeLists.txt:46-66](). Symbol visibility is controlled via version scripts (`libtriton_recommended.ldscript`), exposing only `TRITONBACKEND_*` symbols [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/src/libtriton_recommended.ldscript:16-20]().

Lifecycle hooks such as `TRITONBACKEND_Initialize` and `TRITONBACKEND_Finalize` manage model states and API version verifications [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/src/recommended.cc:79-162]().

```mermaid
graph TD
    subgraph "CMake Build"
        A["CMakeLists.txt"] --> B["FetchContent_MakeAvailable"]
        B --> C["triton-recommended-backend SHARED"]
    end

    subgraph "recommended.cc"
        C --> D["TRITONBACKEND_Initialize"]
        D --> E["TRITONBACKEND_ApiVersion"]
        E --> F["ModelState : public BackendModel"]
    end
```
**Sources:** [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/CMakeLists.txt:46-120](), [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/src/libtriton_recommended.ldscript:16-20](), [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/src/recommended.cc:79-178]()

---

# Page: TAO Toolkit Model Apps

# TAO Toolkit Model Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/apps/reference_apps/README.md](src/apps/reference_apps/README.md)
- [src/apps/tao_apps/README.md](src/apps/tao_apps/README.md)
- [src/apps/tao_apps/apps/tao_others/README.md](src/apps/tao_apps/apps/tao_others/README.md)
- [src/apps/tao_apps/apps/tao_others/deepstream-mdx-perception-app/README.md](src/apps/tao_apps/apps/tao_others/deepstream-mdx-perception-app/README.md)
- [src/apps/tao_apps/apps/tao_others/deepstream-nvocdr-app/README.md](src/apps/tao_apps/apps/tao_others/deepstream-nvocdr-app/README.md)
- [src/apps/tao_apps/deepstream_app_tao_configs/README.md](src/apps/tao_apps/deepstream_app_tao_configs/README.md)
- [src/apps/tao_apps/deepstream_app_tao_configs/download_models.sh](src/apps/tao_apps/deepstream_app_tao_configs/download_models.sh)
- [src/apps/tao_apps/deepstream_app_tao_configs/peoplenet_test.sh](src/apps/tao_apps/deepstream_app_tao_configs/peoplenet_test.sh)
- [src/apps/tao_apps/deepstream_app_tao_configs/peoplenet_triton_test.sh](src/apps/tao_apps/deepstream_app_tao_configs/peoplenet_triton_test.sh)
- [src/apps/tao_apps/deepstream_app_tao_configs/prepare_triton_models.sh](src/apps/tao_apps/deepstream_app_tao_configs/prepare_triton_models.sh)
- [src/apps/tao_apps/download_models.sh](src/apps/tao_apps/download_models.sh)

</details>



## Purpose and Scope
This section covers the reference applications and configuration assets in DeepStream for deploying NVIDIA TAO (Trainable AI Algorithms) pretrained, purpose-built models [src/apps/tao_apps/apps/tao_others/README.md:18-20](). It details model download workflows, TensorRT engine generation via `trtexec`, `nvinfer` and `nvinferserver` configuration structures, and advanced pipeline applications including MDX perception, optical character recognition (`deepstream-nvocdr-app`), pose classification, license plate recognition (`deepstream_lpr_app`), and custom CUDA-accelerated preprocessing libraries [src/apps/tao_apps/apps/tao_others/README.md:93-122]().

Sources: [src/apps/tao_apps/apps/tao_others/README.md:18-20](), [src/apps/tao_apps/apps/tao_others/README.md:93-122]()

## Overview of Supported Models
The TAO sample applications support a wide range of state-of-the-art models provided via NVIDIA NGC [src/apps/tao_apps/apps/tao_others/README.md:37-52]():

| Category | Model Name | NGC Version / Source |
| :--- | :--- | :--- |
| **Detection** | Retail Object Detection Binary | `deployable_retail_object_detection_binary_v2.2.2.3` [src/apps/tao_apps/apps/tao_others/README.md:44]() |
| **Detection** | PeopleNet Transformer | `deployable_v1.1` [src/apps/tao_apps/apps/tao_others/README.md:45]() |
| **Detection** | TrafficCamNet / PeopleNet | `resnet18_trafficcamnet_pruned.onnx`, `resnet34_peoplenet_int8.onnx` [src/apps/tao_apps/download_models.sh:45-57]() |
| **Recognition** | Retail Object Recognition | `deployable_v2.0` [src/apps/tao_apps/apps/tao_others/README.md:46]() |
| **Embedding** | ReIdentificationNet | `deployable_v1.2` [src/apps/tao_apps/apps/tao_others/README.md:47]() |
| **Human Pose** | PoseClassificationNet | `deployable_onnx_v1.0` [src/apps/tao_apps/apps/tao_others/README.md:48]() |
| **OCR** | OCDNet / OCRNet | `deployable_onnx_v2.4`, `deployable_v2.1.1` [src/apps/tao_apps/apps/tao_others/README.md:49-50]() |
| **License Plate** | LPDNet / LPRNet | `pruned_v2.3.1`, `deployable_onnx_v1.1` [src/apps/tao_apps/apps/tao_others/README.md:51-52]() |

Sources: [src/apps/tao_apps/apps/tao_others/README.md:37-52]()

## Model Download, Engine Generation and Build System
DeepStream provides automated shell scripts to download models from NGC and generate TensorRT execution engines [src/apps/tao_apps/download_models.sh:21-126]().

### Download Scripts and Engine Compilation
* `src/apps/tao_apps/download_models.sh`: Downloads ONNX models, class maps, and label lists into local model directories [src/apps/tao_apps/download_models.sh:26-114]().
* `src/apps/tao_apps/deepstream_app_tao_configs/prepare_triton_models.sh`: Automates `trtexec` invocation for generating dynamic shape TensorRT engines for Triton backend deployment [src/apps/tao_apps/deepstream_app_tao_configs/prepare_triton_models.sh:26-83]().

### Custom Preprocessing Library (`nvdspreprocess_lib`)
The custom preprocessing sample implements hardware-accelerated Region of Interest (ROI) extraction, affine transformation, and tensor formatting via CUDA kernels and host wrapper libraries [src/apps/tao_apps/apps/tao_others/README.md:125-130]().

**TAO Preprocessing Pipeline Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputVideo["Raw Video Stream"]
        TaskPreprocess["ROI Extraction & Affine Warp"]
        TaskInfer["Primary GIE Inference"]
    end

    subgraph "Code Entity Space"
        GStreamerSrc["filesrc / uridecoderbin"]
        StreamMux["nvstreammux"]
        PreprocessPlugin["nvdspreprocess"]
        CustomLib["libcustom2d_preprocess.so"]
        InferencePlugin["nvinfer"]
    end

    InputVideo --> GStreamerSrc
    GStreamerSrc --> StreamMux
    StreamMux --> PreprocessPlugin
    PreprocessPlugin --> CustomLib
    CustomLib --> InferencePlugin
```
Sources: [src/apps/tao_apps/apps/tao_others/README.md:125-130](), [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/Makefile:1-49]()

Sources: [src/apps/tao_apps/download_models.sh:26-114](), [src/apps/tao_apps/deepstream_app_tao_configs/prepare_triton_models.sh:26-83](), [src/apps/tao_apps/apps/tao_others/README.md:125-130]()

## Reference Applications and Data Flow
The TAO reference apps are structured under `src/apps/tao_apps/apps/tao_others/` and `src/apps/tao_apps/deepstream_app_tao_configs/` [src/apps/tao_apps/README.md:54-56](), [src/apps/tao_apps/deepstream_app_tao_configs/README.md:18-27]().

### MDX Perception & ReID App (`deepstream-mdx-perception-app`)
Combines detection models (such as PeopleNet Transformer) with secondary re-identification models (ReIdentificationNet) or retail recognition models [src/apps/tao_apps/apps/tao_others/README.md:23-26](). It processes multi-stream input, performs feature embedding extraction, and formats metadata for downstream analytics or messaging [src/apps/tao_apps/apps/tao_others/README.md:19-27]().

### Optical Character Recognition App (`deepstream-nvocdr-app`)
Integrates **OCDNet** (text detection) and **OCRNet** (text recognition) [src/apps/tao_apps/apps/tao_others/README.md:26-27](). Relies on external OCR solution submodules and requires TensorRT OSS plugins for older DeepStream runtimes [src/apps/tao_apps/apps/tao_others/README.md:150]().

### Pose Classification App (`deepstream-pose-classification`)
Takes skeleton keypoints or spatial-temporal inputs and executes `PoseClassificationNet` (`st-gcn_3dbp_nvidia.onnx`) to categorize human actions and postures [src/apps/tao_apps/apps/tao_others/README.md:25](), [src/apps/tao_apps/download_models.sh:102]().

### Car License Plate Recognition App (`deepstream_lpr_app`)
Uses **LPDNet** for vehicle/plate detection and **LPRNet** for character recognition, supporting region-specific dictionaries (`dict_us.txt`, `dict_ch.txt`) [src/apps/tao_apps/apps/tao_others/README.md:28-29](), [src/apps/tao_apps/apps/tao_others/README.md:117-122]().

**TAO Multi-Stage Inference Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SrcVideo["RTSP / File Stream"]
        DetTask["License Plate & Text Detection"]
        RecTask["Character Recognition"]
        Display["OSD / Display Sink"]
    end

    subgraph "Code Entity Space"
        StreamMux["nvstreammux"]
        PrimaryGIE["nvinfer (LPDNet / OCDNet)"]
        SecondaryGIE["nvinfer (LPRNet / OCRNet)"]
        OSDElem["nvdsosd"]
    end

    SrcVideo --> StreamMux
    StreamMux --> PrimaryGIE
    PrimaryGIE -- "Detected ROIs" --> SecondaryGIE
    SecondaryGIE -- "Text/Plate Meta" --> OSDElem
    OSDElem --> Display
```
Sources: [src/apps/tao_apps/apps/tao_others/README.md:26-29](), [src/apps/tao_apps/apps/tao_others/README.md:114-123]()

Sources: [src/apps/tao_apps/apps/tao_others/README.md:18-30](), [src/apps/tao_apps/download_models.sh:102]()

## Inference Configurations and Triton Integration
TAO models can be executed using either `nvinfer` (direct TensorRT execution) or `nvinferserver` (Triton Inference Server client mode) [src/apps/tao_apps/deepstream_app_tao_configs/README.md:41-54]().

### Configuration Mapping
Application configuration files (`deepstream_app_source1_$MODEL.txt` or `.yml`) define the GIE parameters [src/apps/tao_apps/deepstream_app_tao_configs/README.md:58-73]() and point to individual model configuration files under `nvinfer/`, `triton/`, or `triton-grpc/` [src/apps/tao_apps/deepstream_app_tao_configs/README.md:81-101]().

```ini
[primary-gie]
enable=1
plugin-type=0
gpu-id=0
batch-size=1
gie-unique-id=1
config-file=nvinfer/config_infer_primary_peoplenet.txt
```
Sources: [src/apps/tao_apps/deepstream_app_tao_configs/README.md:82-95]()

Sources: [src/apps/tao_apps/deepstream_app_tao_configs/README.md:41-54](), [src/apps/tao_apps/deepstream_app_tao_configs/README.md:82-95]()

---

# Page: Advanced Reference Applications

# Advanced Reference Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/apps/reference_apps/anomaly/README.md](src/apps/reference_apps/anomaly/README.md)
- [src/apps/reference_apps/deepstream-bodypose-3d/README.md](src/apps/reference_apps/deepstream-bodypose-3d/README.md)
- [src/apps/reference_apps/deepstream-bodypose-3d/sources/deepstream_pose_estimation_app.cpp](src/apps/reference_apps/deepstream-bodypose-3d/sources/deepstream_pose_estimation_app.cpp)
- [src/apps/reference_apps/deepstream-custom-tile-config/README.md](src/apps/reference_apps/deepstream-custom-tile-config/README.md)
- [src/apps/reference_apps/deepstream-ipc-test-sr/README.md](src/apps/reference_apps/deepstream-ipc-test-sr/README.md)
- [src/apps/reference_apps/deepstream-vllm-plugin/README.md](src/apps/reference_apps/deepstream-vllm-plugin/README.md)
- [src/apps/reference_apps/deepstream-vllm-plugin/requirements.txt](src/apps/reference_apps/deepstream-vllm-plugin/requirements.txt)
- [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/apps/deepstream-parallel-infer/README.md](src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/apps/deepstream-parallel-infer/README.md)
- [src/apps/reference_apps/pyservicemaker_sample_apps/README.md](src/apps/reference_apps/pyservicemaker_sample_apps/README.md)
- [src/apps/reference_apps/pyservicemaker_sample_apps/pipeline_api/deepstream_nvdsanalytics_test_app/README.md](src/apps/reference_apps/pyservicemaker_sample_apps/pipeline_api/deepstream_nvdsanalytics_test_app/README.md)
- [src/apps/reference_apps/runtime_source_add_delete/README.md](src/apps/reference_apps/runtime_source_add_delete/README.md)
- [src/apps/tao_apps/apps/tao_others/deepstream-pose-classification/README.md](src/apps/tao_apps/apps/tao_others/deepstream-pose-classification/README.md)
- [src/apps/tao_apps/pysm-apps/common/utils.py](src/apps/tao_apps/pysm-apps/common/utils.py)

</details>



This page provides full technical detail on specialized reference applications within the DeepStream SDK. These applications demonstrate advanced capabilities including Vision-Language Model (VLM) integration, 3D body pose estimation, zero-copy IPC buffer sharing, custom tiling configurations, runtime source addition/deletion, parallel branch inference, and optical-flow anomaly detection.

---

## 1. Vision-Language Model (VLM) Integration (`nvvllmvlm`)

The `nvvllmvlm` GStreamer plugin enables integration of Vision-Language Models (such as `Cosmos-Reason2`) into DeepStream pipelines for real-time video understanding and analysis [src/apps/reference_apps/deepstream-vllm-plugin/README.md:18-33](). It collects frames into configurable time segments and performs batch VLM inference asynchronously via background worker threads [src/apps/reference_apps/deepstream-vllm-plugin/README.md:35-39]().

### Implementation Details and Data Flow

The application converts batched DeepStream frames to `video/x-raw(memory:NVMM), format=RGB` before passing them to `nvvllmvlm` [src/apps/reference_apps/deepstream-vllm-plugin/README.md:102-104](). The `--converter-mode` parameter supports `auto`, `default`, and `gpu` options to handle platform-specific RGB conversions on x86 dGPU, ARM SBSA, and Jetson/Thor platforms [src/apps/reference_apps/deepstream-vllm-plugin/README.md:45-55]().

| Feature | Description |
| :--- | :--- |
| **Segment Processing** | Collects frames into windows (e.g., 30s) for batch inference [src/apps/reference_apps/deepstream-vllm-plugin/README.md:161-165](). |
| **Async Inference** | Background worker thread executes inference without blocking pipeline flow [src/apps/reference_apps/deepstream-vllm-plugin/README.md:39-39](). |
| **Multi-Stream** | A single plugin instance processes multiple streams efficiently using per-stream prompts [src/apps/reference_apps/deepstream-vllm-plugin/README.md:40-41](). |
| **Kafka Integration** | Streams results to Kafka topics via `vllm_ds_app_kafka_publish.py` [src/apps/reference_apps/deepstream-vllm-plugin/README.md:119-134](). |

**Title: Vision-Language Pipeline Architecture (Code Entity Mapping)**
```mermaid
graph TD
    Source["uridecodebin"] --> Mux["nvstreammux"]
    Mux --> Conv["nvvideoconvert"]
    Conv --> Plugin["GstNvVllmVlm_nvvllmvlm"]
    Plugin --> Segmenter["VllmSegmenterWorker"]
    Segmenter --> Engine["VllmEngineRunner"]
    Engine --> Publisher["KafkaPublisher"]
```
Sources: [src/apps/reference_apps/deepstream-vllm-plugin/README.md:31-180](), [src/apps/reference_apps/deepstream-vllm-plugin/requirements.txt:1-5]()

---

## 2. 3D Body Pose Estimation (`deepstream-pose-estimation-app`)

The `deepstream-pose-estimation-app` recovers 3D skeletal joints using the KAMA (3D Keypoint Aware Body Mesh Articulation) method [src/apps/reference_apps/deepstream-bodypose-3d/README.md:20-23](). It uses `PeopleNet` for person detection and `BodyPose3DNet` for joint estimation [src/apps/reference_apps/deepstream-bodypose-3d/README.md:30-30]().

### Metadata Structure

The application outputs 34 keypoints in two distinct coordinate spaces [src/apps/reference_apps/deepstream-bodypose-3d/README.md:102-128]():
1. **`pose25d`**: Contains `34x4` floats representing `[x, y, zRel, conf]`. `x` and `y` are image pixel coordinates; `zRel` is relative depth from the root keypoint (pelvis) in millimeters [src/apps/reference_apps/deepstream-bodypose-3d/README.md:121-124]().
2. **`pose3d`**: Contains `34x4` floats representing `[x, y, z, conf]` in world coordinates with the camera as the origin (millimeters) [src/apps/reference_apps/deepstream-bodypose-3d/README.md:126-128]().

### Key Components

* **Custom Parser Library**: Implemented in `src/apps/reference_apps/deepstream-bodypose-3d/sources/nvdsinfer_custom_impl_BodyPose3DNet` to parse raw output tensors from `BodyPose3DNet` [src/apps/reference_apps/deepstream-bodypose-3d/README.md:48-55]().
* **Eigen Dependency**: Relies on `libeigen3-dev` for mathematical transformations and coordinate projections [src/apps/reference_apps/deepstream-bodypose-3d/README.md:37-41]().

**Title: Pose Estimation Flow and Entity Mapping**
```mermaid
graph TD
    App["deepstream_pose_estimation_app.cpp"] --> Parser["libnvdsinfer_custom_impl_BodyPose3DNet.so"]
    Parser --> Tensor["BodyPose3DNet Output Tensors"]
    Tensor --> Keypoints["Pose3d_Pose25d_JSON_Serializer"]
    Keypoints --> Broker["GstNvMsgBroker"]
```
Sources: [src/apps/reference_apps/deepstream-bodypose-3d/README.md:18-139]()

---

## 3. IPC Buffer Sharing & Super-Resolution (`deepstream-ipc-test-app`)

The `deepstream-ipc-test-app` demonstrates zero-copy sharing of decoded video buffers between independent processes using Unix Domain Sockets, combined with a PyTorch Super-Resolution model [src/apps/reference_apps/deepstream-ipc-test-sr/README.md:19-21]().

### Architecture & Data Flow

* **Server Process**: Decodes H.264/H.265 streams, attaches timestamp metadata (`GstReferenceTimestampMeta`), and sends `NvBufSurface` file descriptors over UNIX domain sockets via `nvunixfdsink` [src/apps/reference_apps/deepstream-ipc-test-sr/README.md:99-140]().
* **Client Process**: Receives file descriptors via `nvunixfdsrc`, reconstructs the `NvBufSurface`, and pushes buffers into a downstream DeepStream pipeline for inference and Super-Resolution (SR) [src/apps/reference_apps/deepstream-ipc-test-sr/README.md:103-106]().

**Title: IPC Buffer Sharing Sequence**
```mermaid
sequenceDiagram
    participant S as ServerProcess_nvunixfdsink
    participant U as UnixDomainSocket_tmp_test1
    participant C as ClientProcess_nvunixfdsrc

    Note over S: Decode Stream & Create NvBufSurface
    S->>S: serialize_meta() & add GstReferenceTimestampMeta
    S->>U: Send FD + Serialized Metadata
    U->>C: Transmit FD (Zero-Copy)
    C->>C: deserialize_meta() & Push to Pipeline
    Note over C: Execute Super-Resolution & PGIE
```
Sources: [src/apps/reference_apps/deepstream-ipc-test-sr/README.md:19-141]()

---

## 4. Custom Tile Configuration (`deepstream-custom-tile-config`)

The `deepstream-custom-tile-config` reference application demonstrates how to customize tiling positions and dimensions within `nvmultistreamtiler` [src/apps/reference_apps/deepstream-custom-tile-config/README.md:20-22]().

### Implementation Details

Instead of standard grid layouts, developers populate the `CustomTileConfig` structure to assign specific bounding rectangle coordinates (`x`, `y`, `width`, `height`) for each source stream inside the display window [src/apps/reference_apps/deepstream-custom-tile-config/README.md:21-22]().

```bash
# Run custom tile config with 4 input files
./deepstream-custom-tile-config -i file:///opt/nvidia/deepstream/deepstream/samples/streams/sample_720p.mp4 \
                                   file:///opt/nvidia/deepstream/deepstream/samples/streams/sample_720p.mp4 \
                                   file:///opt/nvidia/deepstream/deepstream/samples/streams/sample_720p.mp4 \
                                   file:///opt/nvidia/deepstream/deepstream/samples/streams/sample_720p.mp4
```

Sources: [src/apps/reference_apps/deepstream-custom-tile-config/README.md:18-53]()

---

## 5. Runtime Source Addition and Deletion (`deepstream-test-rt-src-add-del`)

The `deepstream-test-rt-src-add-del` reference app demonstrates dynamic pipeline reconfiguration to add and remove video sources at runtime [src/apps/reference_apps/runtime_source_add_delete/README.md:21-23]().

### Pipeline Lifecycle & Reconfiguration

* **Pipeline Structure**: `uridecodebin -> nvstreammux -> nvinfer -> nvtracker -> nvtiler -> nvvideoconvert -> nvdsosd -> displaysink` [src/apps/reference_apps/runtime_source_add_delete/README.md:50-50]().
* **Source Addition**: Periodically spawns new `uridecodebin` bins at runtime, dynamically updating `nvstreammux` pads [src/apps/reference_apps/runtime_source_add_delete/README.md:52-53]().
* **Source Deletion**: Once `MAX_NUM_SOURCES` is reached, sources are torn down sequentially until a single source remains [src/apps/reference_apps/runtime_source_add_delete/README.md:54-56]().

Sources: [src/apps/reference_apps/runtime_source_add_delete/README.md:18-58]()

---

## 6. Parallel Inference Reference Application (`deepstream-parallel-infer`)

The `deepstream-parallel-infer` application demonstrates how to split a batched video stream into parallel branches using `tee`, run independent inference models concurrently, and merge the resulting batch metadata using `nvdsmetamux` [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/apps/deepstream-parallel-infer/README.md:18-20]().

### Configuration and Execution

Users define the branching pipeline topology, source selections for preprocessing, and metadata synchronization rules within the application's YAML configuration [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/apps/deepstream-parallel-infer/README.md:18-20]().

```bash
# Run parallel inference app with default configuration
./deepstream-parallel-infer -c ../../configs/apps/bodypose_yolo/source4_1080p_dec_parallel_infer.yml
```

Sources: [src/apps/reference_apps/deepstream_parallel_inference_app/tritonclient/sample/apps/deepstream-parallel-infer/README.md:18-38]()

---

## 7. Anomaly Detection (`deepstream-anomaly-detection-app`)

The anomaly detection reference app (`src/apps/reference_apps/anomaly/`) integrates optical flow (`nvof`, `nvofvisual`) and a custom direction calculation plugin (`dsdirection`) to identify irregular movement patterns [src/apps/reference_apps/anomaly/README.md:20-22]().

### Key Plugins and Execution

* **`dsdirection`**: A custom GStreamer plugin compiled separately from `plugins/gst-dsdirection/` that calculates directional vectors from optical flow tensors [src/apps/reference_apps/anomaly/README.md:33-38]().
* **Inference Selection**: Supports both `nvinfer` and `nvinferserver` via the `-t inferserver` command-line switch [src/apps/reference_apps/anomaly/README.md:81-83]().

```bash
# Run anomaly detection app with inferserver backend
./deepstream-anomaly-detection-app -t inferserver file:///opt/nvidia/deepstream/deepstream/samples/streams/sample_1080p_h264.mp4
```

Sources: [src/apps/reference_apps/anomaly/README.md:18-93]()

---

# Page: 3D Sensing & Sensor Fusion

# 3D Sensing & Sensor Fusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepstream_dockers/README.md](deepstream_dockers/README.md)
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
- [src/apps/reference_apps/deepstream-masktracker/README.md](src/apps/reference_apps/deepstream-masktracker/README.md)
- [src/apps/reference_apps/deepstream-tracker-3d/README.md](src/apps/reference_apps/deepstream-tracker-3d/README.md)
- [src/apps/sample_apps/TritonBackendEnsemble/README](src/apps/sample_apps/TritonBackendEnsemble/README)
- [src/apps/sample_apps/TritonOnnxYolo/README](src/apps/sample_apps/TritonOnnxYolo/README)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion)
- [src/apps/sample_apps/deepstream-lidar-inference-app/README](src/apps/sample_apps/deepstream-lidar-inference-app/README)

</details>



The 3D Sensing & Sensor Fusion subsystem in NVIDIA DeepStream provides advanced capabilities for processing non-video sensor data—such as LiDAR point clouds and depth cameras—and fusing them with multi-camera video streams [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:23-30](). Built on top of the **DS3D framework**, DeepStream enables high-performance 3D spatial perception use cases including Bird's Eye View fusion (BEVFusion), Vehicle-to-Everything (V2X) fusion, single-view 3D tracking, and multi-view 3D tracking [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:32-52]().

As a parent page, this section summarizes the architectural components and links to detailed child pages for implementation specifics.

---

## DS3D Framework Architecture

The DS3D framework offers a flexible, framework-agnostic pipeline architecture designed to handle non-video datatypes alongside standard GStreamer video pipelines [src/utils/ds3d/common/README:16-20](). Data is abstracted using the `ds3d::datamap` structure, allowing distinct sensor streams (such as 2D camera frames and 3D LiDAR points) to be ingested, synchronized, filtered, and rendered [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:23-30]().

**DS3D Logic to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LiDAR Point Cloud Source"]
        B["Camera Video Buffer"]
        C["Sensor Alignment & Calibration"]
    end

    subgraph "Code Entity Space"
        A --> E["ds3d::dataloader"]
        B --> F["ds3d::databridge"]
        E & F --> G["ds3d::datamixer"]
        G --> H["ds3d::datafilter"]
        H --> I["libnvds_3d_alignment_datafilter.so"]
    end
```
Sources: [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:23-30](), [docs/text/DS_Monorepo_FAQ.mdx:70-80]()

For complete reference on individual dataloaders, databridges, filters, mixers, and renderers, see **[DS3D Component Library](#5.3)**.

---

## LiDAR Sensor Fusion (BEVFusion & V2XFusion)

DeepStream provides reference applications demonstrating end-to-end multi-modal sensor fusion pipelines that combine 3D LiDAR point clouds with 2D camera imagery to generate accurate 3D bounding boxes [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:23-30](). 

* **CUDA-BEVFusion**: Fuses data from six cameras and one LiDAR using a chunked TensorRT-optimized model architecture and a Python-based Triton multi-modal inference module (`triton-lmm`) [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:34-40]().
* **V2XFusion**: Implements Vehicle-to-Everything perception pipelines integrating camera and LiDAR data streams with support for batched inference up to batch size 4 [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:48-49]().

**Sensor Fusion Pipeline Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        CAM["Multi-Camera Stream"]
        LIDAR["LiDAR Point Cloud"]
        INFER["Triton Inference"]
        RENDER["GLES Ensemble Render"]
    end

    subgraph "Code Entity Space"
        CAM --> BRIDGE["ds3d::databridge"]
        LIDAR --> LOADER["ds3d::dataloader"]
        BRIDGE & LOADER --> MIXER["ds3d::datamixer"]
        MIXER --> FILTER["libnvds_tritoninferfilter.so"]
        FILTER --> RENDER_SINK["libnvds_3d_gles_ensemble_render.so"]
    end
```
Sources: [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:34-40](), [docs/text/DS_Monorepo_FAQ.mdx:75-90]()

For details on model preparation scripts, calibration, datamap architecture, and execution instructions, see **[LiDAR Sensor Fusion (BEVFusion & V2XFusion)](#5.1)**.

---

## Multi-View 3D Tracking (MV3DT)

The Multi-View 3D Tracking (`deepstream-tracker-3d-multi-view`) system coordinates tracking across multiple overlapping and non-overlapping camera feeds. By projecting 2D camera detections into a unified 3D physical world coordinate space using camera projection matrices, the system maintains consistent target identities and outputs spatial intelligence data via Kafka [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:32-52]().

For details on inter-camera communication via MQTT, Bird's Eye View (BEV) visualization, and the auto-configurator tool, see **[Multi-View 3D Tracking (MV3DT)](#5.2)**.

Sources: [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:32-52]()

---

# Page: LiDAR Sensor Fusion (BEVFusion & V2XFusion)

# LiDAR Sensor Fusion (BEVFusion & V2XFusion)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [deepstream_dockers/README.md](deepstream_dockers/README.md)
- [docs/content/DS3D_sensor_fusion_v2xfusion_snapshot.png](docs/content/DS3D_sensor_fusion_v2xfusion_snapshot.png)
- [src/apps/reference_apps/deepstream-masktracker/README.md](src/apps/reference_apps/deepstream-masktracker/README.md)
- [src/apps/reference_apps/deepstream-tracker-3d-multi-view/figures/MV3DT_12cam_live.gif](src/apps/reference_apps/deepstream-tracker-3d-multi-view/figures/MV3DT_12cam_live.gif)
- [src/apps/reference_apps/deepstream-tracker-3d/README.md](src/apps/reference_apps/deepstream-tracker-3d/README.md)
- [src/apps/sample_apps/TritonBackendEnsemble/README](src/apps/sample_apps/TritonBackendEnsemble/README)
- [src/apps/sample_apps/TritonOnnxYolo/README](src/apps/sample_apps/TritonOnnxYolo/README)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/bevfusion/docker_build_bevfusion_image.sh](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/bevfusion/docker_build_bevfusion_image.sh)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/bevfusion/docker_run_ds3d_sensor_fusion_bevfusion_pipeline.sh](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/bevfusion/docker_run_ds3d_sensor_fusion_bevfusion_pipeline.sh)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/bevfusion/docker_run_generate_trt_engine_models.sh](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/bevfusion/docker_run_generate_trt_engine_models.sh)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/bevfusion/docker_run_triton_server_bevfusion.sh](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/bevfusion/docker_run_triton_server_bevfusion.sh)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/data/nuscene.tar.gz](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/data/nuscene.tar.gz)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/ds3d_lidar_video_sensor_v2x_fusion.yml](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/ds3d_lidar_video_sensor_v2x_fusion.yml)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/ds3d_lidar_video_sensor_v2x_fusion_single_batch.yml](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/ds3d_lidar_video_sensor_v2x_fusion_single_batch.yml)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/lidar_nuscene_data_list.yaml](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/lidar_nuscene_data_list.yaml)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/docker_run_ds3d_sensor_fusion_v2x_pipeline.sh](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/docker_run_ds3d_sensor_fusion_v2x_pipeline.sh)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/docker_run_generate_v2x_trt_engine_model.sh](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/docker_run_generate_v2x_trt_engine_model.sh)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/prepare.sh](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/prepare.sh)
- [src/apps/sample_apps/deepstream-lidar-inference-app/README](src/apps/sample_apps/deepstream-lidar-inference-app/README)

</details>



The `deepstream-3d-lidar-sensor-fusion` application demonstrates multi-modal sensor fusion using the DeepStream 3D (DS3D) framework. It integrates LiDAR and camera data for 3D object detection, supporting complex architectures like **CUDA-BEVFusion** (6-camera + 1-LiDAR) and **V2XFusion** (Vehicle-to-Everything). The application leverages `ds3d::datamap` to bridge traditional 2D media pipelines with 3D point cloud processing, utilizing Triton Inference Server for model execution and GLES for ensemble rendering of multi-view outputs [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:23-30]().

Sources: `src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:23-30`()

## Architecture & Datamap Data Flow

The application bridges a standard DeepStream 2D pipeline (handling camera streams) with a DS3D 3D pipeline (handling LiDAR). Data from both domains are merged into a unified `ds3d::datamap` for synchronized inference [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:23-30]().

### Pipeline Execution Flow
1. **Camera Pipeline**: Decodes video via `nvv4l2decoder`, muxes streams, and applies preprocessing. A `ds3d::databridge` converts the `NvBufSurface` into a `ds3d::datamap` [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion:134-135]().
2. **LiDAR Pipeline**: A `ds3d::dataloader` reads point cloud data (e.g., `.bin` files from NuScenes or V2X datasets). A `ds3d::datafilter` performs LiDAR-specific preprocessing [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:23-28]().
3. **Fusion (Mixer)**: The `ds3d::datamixer` synchronizes the camera and LiDAR data maps based on timestamps [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion:136-138]().
4. **Inference**: The combined data is passed to `ds3d::datatfiler->tritoninferfilter` for 3D detection [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:28-30]().
5. **Rendering**: Results are visualized using `ds3d_gles_ensemble_render` for Bird's Eye View (BEV) and camera-projection overlays [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:29-30]().

### DS3D Component Mapping (Code Entity Space)
The following diagram bridges natural language concepts to exact code entities, plugins, and configuration structures involved in the sensor fusion pipeline.

```mermaid
graph TD
    subgraph "2D Camera Branch"
        CamSrc["gst-parse-bin"] -->| "NvBufSurface" | DataBridge["ds3d::databridge"]
        DataBridge -->| "DS3D::ColorFrame" | DataMixer["ds3d::datamixer"]
    end

    subgraph "3D LiDAR Branch"
        LidarSrc["ds3d::dataloader"] -->| "DS3D::LidarXYZI" | LidarFilter["ds3d::datafilter"]
        LidarFilter -->| "DS3D::LidarFeatureTensor" | DataMixer
    end

    subgraph "Fusion & Inference"
        DataMixer -->| "Merged ds3d::datamap" | AlignFilter["ds3d::datafilter"]
        AlignFilter -->| "Calibrated Data" | TritonFilter["ds3d::datafilter"]
        TritonFilter -->| "3D BBoxes" | DataRender["ds3d::datarender"]
    end
```

Sources: `src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:23-30`(), `src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion:134-142]()

## CUDA-BEVFusion Implementation

CUDA-BEVFusion integrates data from 6 cameras and 1 LiDAR sensor. The model is optimized by chunking it into multiple TensorRT engines [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:34-36]().

* **Triton-LMM**: A Python-based multi-modal inference module (`triton-lmm`) is used to integrate the Python-based BEVFusion model with the Triton Inference Server [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:37-40]().
* **Model Preparation**: A dedicated script `bevfusion/docker_run_generate_trt_engine_models.sh` downloads model chunks and converts them to TensorRT engines with INT8 precision [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:110-116]().
* **Deployment**: The Triton server must run on x86 with GPU Compute Capability 8.0+, while the DS3D pipeline can run on both x86 and Jetson [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:45-46]().

Sources: `src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:34-46`(), `src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/bevfusion/docker_run_generate_trt_engine_models.sh:1-50`()

## V2XFusion & Calibration

V2XFusion focuses on Vehicle-to-Everything scenarios, typically processing 1 camera and 1 LiDAR stream with a batch size of 4 [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:48-49]().

### Calibration and Matrix Transformations
The `lidar_alignment_filter` uses calibration matrices to align LiDAR points with camera frames [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion:137-141]().
* **Intrinsics**: Defined via `cam_intrinsic` matrix [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/prepare.sh:1-30]() (referencing perspective and focal parameters).
* **Extrinsics**: Defined via `lidar_to_cam_extrisic` matrix (transformation from LiDAR coordinate system to Camera coordinate system).

### Model Execution
The inference is handled by `libnvds_tritoninferfilter.so` using the `createLidarInferenceFilter` function [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:28-40](). It requires a custom preprocessing library `libnvds_3d_v2x_infer_custom_preprocess.so` to handle multi-modal tensor inputs [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/prepare.sh:22-24]().

Sources: `src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:48-51`(), `src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/prepare.sh:22-24]()

## Triton Integration & GLES Ensemble Rendering

The DS3D framework abstracts inference execution through `tritoninferfilter`, communicating either via native C-API or gRPC with a remote Triton Inference Server instance [src/apps/sample_apps/deepstream-3d-lidar-inference-app/README:58-60]().

* **Triton Modes**: `triton_mode_CAPI.txt` enables in-process native execution, while `triton_mode_GRPC.txt` enables cross-container distributed execution [src/apps/sample_apps/deepstream-3d-lidar-inference-app/README:75-77]().
* **GLES Ensemble Rendering**: The `ds3d_gles_ensemble_render` renderer component (`ds3d::datarender`) utilizes OpenGL ES to project 3D bounding boxes and point cloud layers directly onto decoded camera frames or 3D coordinate grids [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:29-30](), [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion:139-141]().

Sources: `src/apps/sample_apps/deepstream-3d-lidar-inference-app/README:58-77`(), `src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:29-30]()

## Docker-Based Model & Environment Preparation

The application provides a comprehensive suite of shell scripts for containerized environment provisioning and TensorRT engine generation [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:87-126](), [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/prepare.sh:40-70]().

| Script | Purpose | Code Entity / Script Path |
| :--- | :--- | :--- |
| Image Builder | Builds the `deepstream-triton-bevfusion` image containing `libspconv` | `bevfusion/docker_build_bevfusion_image.sh` [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/bevfusion/docker_build_bevfusion_image.sh:40-95]() |
| Engine Generator (BEVFusion) | Mounts host directories to build BEVFusion TRT engines | `bevfusion/docker_run_generate_trt_engine_models.sh` [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README:123-126]() |
| Engine Generator (V2X) | Generates V2XFusion engines using `trtexec` with sparsity | `v2xfusion/scripts/docker_run_generate_v2x_trt_engine_model.sh` [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/docker_run_generate_v2x_trt_engine_model.sh:54-63]() |
| Pipeline Runner | Executes the V2X fusion pipeline inside the container | `v2xfusion/scripts/docker_run_ds3d_sensor_fusion_v2x_pipeline.sh` [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/docker_run_ds3d_sensor_fusion_v2x_pipeline.sh:92-101]() |

### Model Preparation Workflow (Code Entity Space)
The following sequence diagram maps the execution scripts to underlying TensorRT and container operations.

```mermaid
sequenceDiagram
    participant HostUser as "HostShell"
    participant ScriptLauncher as "docker_run_generate_v2x_trt_engine_model.sh"
    participant ModelBuilderContainer as "ModelBuilderContainer"
    participant TrtExec as "TrtExec"
    
    HostUser->>ScriptLauncher: "ExecuteScript"
    ScriptLauncher->>ModelBuilderContainer: "DockerRun"
    ModelBuilderContainer->>ModelBuilderContainer: "CheckPreprocessorLib"
    ModelBuilderContainer->>TrtExec: "RunTrtexec"
    TrtExec-->>ModelBuilderContainer: "GenerateEngine"
    ModelBuilderContainer->>ScriptLauncher: "CopyArtifacts"
    ScriptLauncher-->>HostUser: "PipelineReady"
```

Sources: `src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/docker_run_generate_v2x_trt_engine_model.sh:54-67](), `src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/v2xfusion/scripts/prepare.sh:40-70]()

---

# Page: Multi-View 3D Tracking (MV3DT)

# Multi-View 3D Tracking (MV3DT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/apps/reference_apps/deepstream-bodypose-3d/download_models.sh](src/apps/reference_apps/deepstream-bodypose-3d/download_models.sh)
- [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md](src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md)
- [src/apps/reference_apps/deepstream-tracker-3d-multi-view/assets/datasets.zip](src/apps/reference_apps/deepstream-tracker-3d-multi-view/assets/datasets.zip)
- [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md](src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md)
- [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/step-by-step-deepstream.md](src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/step-by-step-deepstream.md)
- [src/apps/reference_apps/deepstream-tracker-3d-multi-view/scripts/setup_prerequisites.sh](src/apps/reference_apps/deepstream-tracker-3d-multi-view/scripts/setup_prerequisites.sh)
- [src/apps/reference_apps/deepstream-tracker-3d-multi-view/scripts/test_12cam_ds.sh](src/apps/reference_apps/deepstream-tracker-3d-multi-view/scripts/test_12cam_ds.sh)

</details>



Multi-View 3D Tracking (MV3DT) is a distributed, real-time multi-view multi-target 3D tracking framework within the DeepStream 9.2 SDK designed for large-scale, calibrated camera networks [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:22-24](). It delivers robust object tracking and identity consistency across complex environments by leveraging camera projection matrices and geometric 3D state estimation [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:22-24]().

## System Architecture and Data Flow

The MV3DT pipeline synchronizes multiple camera streams, executes TensorRT inference, applies multi-object tracking with inter-camera communication via MQTT, and exports unified 3D tracking data via Kafka [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:22-32]().

### Component Interaction and Code Mapping

This diagram bridges natural language functional blocks to actual codebase scripts, binaries, and libraries.

"MV3DT Component and Code Entity Mapping"
```mermaid
graph TD
    subgraph "AutomationAndSetup"
        A["setup_prerequisites.sh"] --> B["datasets.zip"]
        A --> C["libnvds_infercustomparser_tao.so"]
    end

    subgraph "PipelineConfiguration"
        D["deepstream_auto_configurator.py"] --> E["config_deepstream.txt"]
        D --> F["config_tracker.yml"]
        D --> G["config_msgconv.txt"]
    end

    subgraph "DeepStreamExecutionRuntime"
        H["deepstream-test5-app"] --> I["nvinfer_PGIE"]
        I --> J["nvtracker_libnvds_nvmultiobjecttracker.so"]
        J <-->|"MosquittoMQTTClient"| K["MosquittoBroker_port1883"]
        J --> L["nvmsgbroker_nvmsgconv"]
    end

    subgraph "EgressAndVisualization"
        L --> M["KafkaBroker_mv3dt_topic"]
        M --> N["kafka_bev_visualizer.py"]
    end
```
Sources: [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:22-32](), [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md:42-130](), [src/apps/reference_apps/deepstream-tracker-3d-multi-view/scripts/setup_prerequisites.sh:132-180]()

## Supported AI Models & Detection Configuration

The reference implementation supports three primary detector models optimized for TensorRT execution under DeepStream 9.2 [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:24-24]():

| Model Name | NGC Source / Architecture | Custom Parser Path | Key Configuration Requirements |
| :--- | :--- | :--- | :--- |
| **PeopleNet Transformer** | `peoplenet_transformer_v2` (DINO / ONNX op17) [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:24](), [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md:45]() | `models/PeopleNetTransformer/custom_parser/` [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md:53-60]() | Default detector; uses custom parser library `libnvds_infercustomparser_tao.so` [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md:60]() |
| **RT-DETR 2D Warehouse** | `rtdetr_2d_warehouse` (EfficientVIT-L2) [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:24](), [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md:46]() | `models/RTDETR/custom_parser/` [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md:62-69]() | Requires `strongly-typed=1` on Blackwell GPUs [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:43]() |
| **PeopleNet v2.6.3** | `peoplenet` (DetectNet_v2 / ResNet34) [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:24](), [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md:47]() | Standard DeepStream parser | Quantized INT8/FP16 ONNX backbone |

Sources: [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:22-25](), [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md:42-70](), [src/apps/reference_apps/deepstream-tracker-3d-multi-view/scripts/test_12cam_ds.sh:21-35]()

## Inter-Camera Communication & Messaging Subsystem

MV3DT relies on dual messaging fabrics for coordination and export:
1. **MQTT (Mosquitto)**: Enables low-latency communication between distributed camera tracker instances for identity assignment and cross-camera matching [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md:72-85](). The broker should be configured with `set_tcp_nodelay true` in `/etc/mosquitto/conf.d/mv3dt.conf` to minimize network stack latency [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md:81-83]().
2. **Apache Kafka**: Acts as the high-throughput egress conduit for 3D tracking metadata payloads [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md:107-130](). Payloads are published to the `mv3dt` topic and subsequently consumed by visualization clients [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md:130-137]() and `kafka_bev_visualizer.py` [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/step-by-step-deepstream.md:68-73]().

Sources: [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:31](), [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/manual-setup.md:72-137](), [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/step-by-step-deepstream.md:68-73]()

## Auto-Configurator and Setup Workflow

Setting up an MV3DT environment involves automated asset deployment, parser compilation, and pipeline generation via utility scripts.

"MV3DT Initialization and Execution Sequence"
```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "scripts/setup_prerequisites.sh"
    participant AutoConfig as "utils/deepstream_auto_configurator.py"
    participant BEVVis as "utils/kafka_bev_visualizer.py"
    participant AppBin as "deepstream-test5-app"

    User->>Script: Run setup script (downloads models, pulls container)
    Script->>User: Prerequisites verified (Driver 580+, Docker, Java)
    User->>AutoConfig: Generate configs (--dataset-dir, --enable-msg-broker)
    AutoConfig->>User: Produce config_deepstream.txt & config_tracker.yml
    User->>BEVVis: Start real-time Bird's Eye View client (optional)
    User->>AppBin: Launch docker run with ghcr.io/nvidia/deepstream:9.2-triton-multiarch
```
Sources: [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:36-85](), [src/apps/reference_apps/deepstream-tracker-3d-multi-view/docs/step-by-step-deepstream.md:47-98](), [src/apps/reference_apps/deepstream-tracker-3d-multi-view/scripts/setup_prerequisites.sh:52-180]()

## Platform Specifics and Known Limitations

When deploying on specialized NVIDIA hardware architectures under DeepStream 9.2, take note of the following operational considerations:
* **Jetson Thor**: Large 12-camera configurations may encounter file descriptor limitations inside third-party libraries such as `libmosquitto` [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:41-41]().
* **Blackwell GPUs (RTX PRO 2000-6000 Blackwell, GB10, GB200, DGX Spark)**: RT-DETR model execution requires `strongly-typed=1` in the `[property]` section of `config_templates/config_pgie_rt_detr.txt` to avoid generating empty detections and tracking outputs [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:43-43](). Cached engines must be purged if re-compiled without this setting [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:43-43]().
* **NVIDIA B200**: PeopleNetTransformer models may occasionally trigger segmentation faults during memory allocation under heavy inference loads; passing `-e MALLOC_CHECK_=3` to the container execution environment mitigates this behavior [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:45-45]().

Sources: [src/apps/reference_apps/deepstream-tracker-3d-multi-view/README.md:39-46]()

---

# Page: DS3D Component Library

# DS3D Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils/ds3d/common/README](src/utils/ds3d/common/README)
- [src/utils/ds3d/databridge/video/README](src/utils/ds3d/databridge/video/README)
- [src/utils/ds3d/datafilter/alignment/README](src/utils/ds3d/datafilter/alignment/README)
- [src/utils/ds3d/datafilter/depth2point/README](src/utils/ds3d/datafilter/depth2point/README)
- [src/utils/ds3d/datafilter/lidar_preprocess/Makefile](src/utils/ds3d/datafilter/lidar_preprocess/Makefile)
- [src/utils/ds3d/datafilter/lidar_preprocess/README](src/utils/ds3d/datafilter/lidar_preprocess/README)
- [src/utils/ds3d/datafilter/lidarinference/README](src/utils/ds3d/datafilter/lidarinference/README)
- [src/utils/ds3d/datafilter/sensorfusion_cluster/README](src/utils/ds3d/datafilter/sensorfusion_cluster/README)
- [src/utils/ds3d/dataloader/depthsource/README](src/utils/ds3d/dataloader/depthsource/README)
- [src/utils/ds3d/dataloader/lidarsource/Makefile](src/utils/ds3d/dataloader/lidarsource/Makefile)
- [src/utils/ds3d/dataloader/lidarsource/README](src/utils/ds3d/dataloader/lidarsource/README)
- [src/utils/nvds_msgapi/azure_protocol_adaptor/device_client/Makefile](src/utils/nvds_msgapi/azure_protocol_adaptor/device_client/Makefile)
- [src/utils/nvds_msgapi/azure_protocol_adaptor/module_client/Makefile](src/utils/nvds_msgapi/azure_protocol_adaptor/module_client/Makefile)

</details>



The DS3D Component Library (`src/utils/ds3d`) provides the foundational runtime abstractions, dataloaders, datafilters, databridges, datamixers, and datarenderers required for 3D sensing, multi-sensor calibration, depth processing, and sensor fusion pipelines in NVIDIA DeepStream `[src/utils/ds3d/common/README:16-20]()`. The architecture is framework-agnostic, separating core tensor/frame management from GStreamer bindings while retaining seamless integration capabilities via `GstAppSrc`, `GstAppSink`, and custom GStreamer plugins `[src/utils/ds3d/common/README:22-23]()`.

---

## 1. DS3D Common Runtime (`libnvds_3d_common.so`)

The DS3D common runtime manages memory containers, 2D/3D frame wrappers, and abstract interfaces for all specialized modules `[src/utils/ds3d/common/README:16-20]()`. It defines the core key-value container `ds3d::datamap`, which securely passes multi-sensor data streams between decoupled processing stages `[src/utils/ds3d/common/README:16-17]()`.

### Core Interfaces & Classes
* **`ds3d::datamap`**: A dictionary-like container backed by `NvDs3d_CreateDataHashMap` providing thread-safe key-value lookup for tensors, intrinsic/extrinsic matrices, and point clouds `[src/utils/ds3d/common/README:25-28]()`.
* **Abstract Processors**: Defines base interfaces including `ds3d::dataloader`, `ds3d::datafilter`, `ds3d::datarender`, `ds3d::databridge`, and `ds3d::datamixer` `[src/utils/ds3d/common/README:17-19]()`.
* **Configuration Helpers**: Parses YAML component configurations via header utilities `[src/utils/ds3d/common/README:19]()` located in `includes/ds3d/common/hpp/yaml_config.hpp` `[src/utils/ds3d/common/README:36]()`.

```mermaid
graph TD
    YAMLConfig["yaml_config.hpp"] -->|Parsed via| DataMap["ds3d::datamap"]
    DataMap -->|Managed by| CAPI["NvDs3d_CreateDataHashMap"]
    CAPI -->|Linked in| CommonLib["libnvds_3d_common.so"]
    CommonLib -->|Consumed by| BaseFilter["BaseImplDataFilter"]

    classDef default stroke:#000,fill:none;
```
*Sources: [src/utils/ds3d/common/README:16-41]*

---

## 2. Dataloaders (`lidarsource`, `depthsource`, `realsense`)

Dataloaders implement the `ds3d::dataloader` or `ds3d::SyncImplDataLoader` interface to ingest raw sensor data or prerecorded datasets and package them into `ds3d::datamap` structures `[src/utils/ds3d/dataloader/lidarsource/README:16-17](), [src/utils/ds3d/dataloader/depthsource/README:39-40]()`.

### LiDAR File Source (`libnvds_lidarfileread.so`)
* **Role**: Reads point cloud datasets (e.g., BIN or PCD formats) from disk and populates `ds3d::datamap` `[src/utils/ds3d/dataloader/lidarsource/README:16-17]()`.
* **Entry Point C-API**: `createLidarFileLoader` `[src/utils/ds3d/dataloader/lidarsource/Makefile:43]()`.
* **GStreamer Integration**: Loaded dynamically into `GstAppSrc` via `NvDs3D_CreateDataLoaderSrc(config)` `[src/utils/ds3d/dataloader/depthsource/README:28-29]()`.

### Depth/Colour File Data Loader (`libnvds_3d_depth_datasource.so`)
* **Role**: Reads depth and colour image frames from files and produces a `ds3d::datamap` for offline replay `[src/utils/ds3d/dataloader/depthsource/README:16-19]()`.
* **Entry Point C-API**: `createDepthColorLoader` `[src/utils/ds3d/dataloader/depthsource/README:24-26]()`.

```mermaid
graph TD
    LidarFile["Dataset Files"] -->|Read by| LidarLoader["createLidarFileLoader"]
    DepthFile["Depth/Colour Files"] -->|Read by| DepthLoader["createDepthColorLoader"]
    LidarLoader -->|Outputs| DataMap["ds3d::datamap"]
    DepthLoader -->|Outputs| DataMap

    classDef default stroke:#000,fill:none;
```
*Sources: [src/utils/ds3d/dataloader/lidarsource/Makefile:43](), [src/utils/ds3d/dataloader/depthsource/README:16-36]*

---

## 3. Databridge and Datafilters

Datafilters inherit from `ds3d::BaseImplDataFilter` to perform coordinate transformations, point-cloud generation, tensor inference, and sensor clustering `[src/utils/ds3d/datafilter/alignment/README:37-38]()`. Databridges connect standard DeepStream 2D video pipelines to DS3D 3D pipelines `[src/utils/ds3d/databridge/video/README:16-20]()`.

### Video Databridge (`libnvds_3d_video_databridge.so`)
* **Role**: Takes `NvBufSurface` and `NvDsBatchMeta` from incoming video batches and exposes them as 2D frames and object metadata inside a `ds3d::datamap` `[src/utils/ds3d/databridge/video/README:16-20]()`.
* **Entry Point C-API**: `createVideoBridge2d3d` `[src/utils/ds3d/databridge/video/README:26-27]()`.

### LiDAR Alignment Filter (`libnvds_3d_alignment_datafilter.so`)
* **Role**: Applies extrinsic calibration transforms to align LiDAR point clouds into a shared camera coordinate system `[src/utils/ds3d/datafilter/alignment/README:16-19]()`.
* **Entry Point C-API**: `createLidarAlignmentFilter` `[src/utils/ds3d/datafilter/alignment/README:24-26]()`.

### Depth-to-Point Filter (`libnvds_3d_depth2point_datafilter.so`)
* **Role**: Converts 2D depth frames into 3D point clouds and constructs UV-coordinate correspondence maps using camera intrinsics `[src/utils/ds3d/datafilter/depth2point/README:16-20]()`.
* **Entry Point C-API**: `createDepth2PointFilter` `[src/utils/ds3d/datafilter/depth2point/README:25-27]()`.

### LiDAR Preprocess Filter (`libnvds_3d_lidar_preprocess_datafilter.so`)
* **Role**: Implements custom voxelization and point cloud preprocessing routines on `ds3d::datamap` data `[src/utils/ds3d/datafilter/lidar_preprocess/README:16-20]()`.
* **Entry Point C-API**: `createLidarPreprocessFilter` `[src/utils/ds3d/datafilter/lidar_preprocess/README:24-26]()`.

### Sensor Fusion Cluster Filter (`libnvds_3d_sensor_fusion_cluster.so`)
* **Role**: Clusters per-sensor 3D detections from multiple modalities into a single fused object list `[src/utils/ds3d/datafilter/sensorfusion_cluster/README:16-20]()`.
* **Entry Point C-API**: `CreateFilter_SensorFusionCluster` `[src/utils/ds3d/datafilter/sensorfusion_cluster/README:24-26]()`.

```mermaid
graph TD
    InputMap["ds3d::datamap Input"] -->|Bridge Video| VideoBridge["createVideoBridge2d3d"]
    InputMap -->|Align Extrinsics| AlignFilter["createLidarAlignmentFilter"]
    InputMap -->|Convert Depth| DepthFilter["createDepth2PointFilter"]
    InputMap -->|Voxelize| PreprocessFilter["createLidarPreprocessFilter"]
    InputMap -->|Cluster Fusions| ClusterFilter["CreateFilter_SensorFusionCluster"]
    VideoBridge --> OutputMap["ds3d::datamap Output"]
    AlignFilter --> OutputMap
    DepthFilter --> OutputMap
    PreprocessFilter --> OutputMap
    ClusterFilter --> OutputMap

    classDef default stroke:#000,fill:none;
```
*Sources: [src/utils/ds3d/databridge/video/README:16-34](), [src/utils/ds3d/datafilter/alignment/README:16-34](), [src/utils/ds3d/datafilter/depth2point/README:16-34](), [src/utils/ds3d/datafilter/lidar_preprocess/README:16-34](), [src/utils/ds3d/datafilter/sensorfusion_cluster/README:16-34]*

---

## 4. Mixers and Renderers (`gl3d`, `lidarsink`)

Mixers combine multiple sensor streams by timestamp, while renderers provide visualization output via OpenGL ES.

### Multi-Sensor Mixer (`libnvds_3d_multisensor_mixer.so`)
* **Role**: Implements `ds3d::datamixer` to synchronize and aggregate multiple camera and LiDAR streams into a unified `ds3d::datamap` batch for sensor fusion pipelines `[src/utils/ds3d/datamixer/multisensor/README:16-20]()`.
* **Entry Point C-API**: `createMultiSensorMixer` `[src/utils/ds3d/datamixer/multisensor/README:25-27]()`.

### OpenGL ES 3D Renderer (`libnvds_3d_gl_datarender.so`)
* **Role**: Renders 2D depth streams, colored point clouds, or LiDAR scenes with 3D bounding boxes in an interactive OpenGL ES window `[src/utils/ds3d/datarender/gl3d/README:16-29]()`.
* **Entry Point C-APIs**:
  * `createDepthStreamDataRender` `[src/utils/ds3d/datarender/gl3d/README:27]()`
  * `createPointCloudDataRender` `[src/utils/ds3d/datarender/gl3d/README:28]()`
  * `createLidarDataRender` `[src/utils/ds3d/datarender/gl3d/README:29]()`

```mermaid
graph TD
    MultiMixer["createMultiSensorMixer"] -->|Synchronized Datamap| RenderModule["libnvds_3d_gl_datarender.so"]
    RenderModule -->|Depth Streams| DepthRender["createDepthStreamDataRender"]
    RenderModule -->|Point Clouds| PointRender["createPointCloudDataRender"]
    RenderModule -->|LiDAR Scenes| LidarRender["createLidarDataRender"]

    classDef default stroke:#000,fill:none;
```
*Sources: [src/utils/ds3d/datamixer/multisensor/README:16-27](), [src/utils/ds3d/datarender/gl3d/README:16-30]*

---

## Sources
* `[src/utils/ds3d/common/README:16-41]()`
* `[src/utils/ds3d/dataloader/lidarsource/Makefile:43]()`
* `[src/utils/ds3d/dataloader/depthsource/README:16-48]()`
* `[src/utils/ds3d/databridge/video/README:16-34]()`
* `[src/utils/ds3d/datafilter/alignment/README:16-34]()`
* `[src/utils/ds3d/datafilter/depth2point/README:16-34]()`
* `[src/utils/ds3d/datafilter/lidar_preprocess/README:16-34]()`
* `[src/utils/ds3d/datafilter/sensorfusion_cluster/README:16-34]()`

---

# Page: Cloud Messaging & Analytics

# Cloud Messaging & Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [scripts/print_env.sh](scripts/print_env.sh)
- [src/README.md](src/README.md)
- [src/apps/sample_apps/README.md](src/apps/sample_apps/README.md)
- [src/apps/sample_apps/deepstream-infer-tensor-meta-test/README](src/apps/sample_apps/deepstream-infer-tensor-meta-test/README)
- [src/gst-plugins/README.md](src/gst-plugins/README.md)
- [src/service-maker/README.md](src/service-maker/README.md)
- [src/utils/README.md](src/utils/README.md)
- [src/utils/ds3d/README.md](src/utils/ds3d/README.md)
- [src/utils/nvds_msgapi/README.md](src/utils/nvds_msgapi/README.md)

</details>



This page provides a high-level overview of the DeepStream cloud connectivity and spatial analytics subsystems. These components bridge on-device computer vision pipelines with cloud infrastructure, message brokers, and live management control planes. For deep technical details, configuration schemas, and advanced topologies, see the child pages:
- [Message Broker & Protocol Adaptors](#6.1)
- [Analytics & Spatial Intelligence](#6.2)

---

## System Overview

DeepStream transforms raw video frames and detection bounding boxes into actionable business intelligence by combining spatial analytics with standardized cloud messaging protocols. The pipeline tracks objects using `nvtracker` (`gst-nvtracker`), analyzes their movement and spatial relationships using `nvdsanalytics` (`gst-nvdsanalytics`), serializes the generated events via `nvmsgconv` (`libnvds_msgconv.so`), and publishes payloads to cloud brokers via `nvmsgbroker` (`gst-nvmsgbroker`) utilizing the `nvds_msgapi` framework.

**Vision to Cloud Metadata Flow**
```mermaid
graph TD
    subgraph "Vision Pipeline & Analytics"
        nvtracker["gst-nvtracker"] --> |"NvDsBatchMeta"| nvdsanalytics["gst-nvdsanalytics"]
        nvdsanalytics --> |"Event Metadata"| nvmsgconv["libnvds_msgconv.so"]
    end

    subgraph "Messaging Subsystem (nvds_msgapi)"
        nvmsgconv --> |"JSON/Protobuf Payload"| gstnvmsgbroker["gst-nvmsgbroker"]
        gstnvmsgbroker --> libnvds_msgbroker["libnvds_msgbroker.so"]
        libnvds_msgbroker --> ProtocolAdaptors["libnvds_kafka_proto.so / libnvds_mqtt_proto.so"]
    end

    subgraph "External Brokers"
        ProtocolAdaptors -.-> |"Kafka / MQTT / AMQP / Redis"| Broker["Cloud / Edge Message Broker"]
    end
```
**Sources:** [src/utils/README.md:49-58](), [src/gst-plugins/README.md:52-55]()

---

## Message Broker & Protocol Adaptors

The messaging subsystem relies on the **DeepStream Messaging Interface (DSMI)** API defined in `nvds_msgapi` (`src/utils/nvds_msgapi/`) [src/utils/README.md:57](). This architecture isolates pipeline code from specific wire protocols, enabling developers to switch messaging backends dynamically. Protocol adaptors are implemented as standalone shared libraries loaded at runtime by `libnvds_msgbroker.so` [src/utils/README.md:53]().

Payload serialization is handled by dedicated conversion libraries such as `libnvds_msgconv.so` [src/utils/README.md:54](), `libnvds_msgconv_mega.so` [src/utils/README.md:55](), and `libnvds_msgconv_mega2d.so` [src/utils/README.md:56](), which map internal `NvDsBatchMeta` structures into structured JSON or Protobuf messages.

For comprehensive configuration guides, message schemas, and broker authentication settings, see **[Message Broker & Protocol Adaptors](#6.1)**.

**Sources:** [src/utils/README.md:49-58](), [src/utils/nvds_msgapi/README.md:18-36]()

---

## Analytics & Spatial Intelligence

The analytics subsystem evaluates object tracking states against geometric configurations to detect spatial events. Powered by the `gst-nvdsanalytics` GStreamer plugin [src/gst-plugins/README.md:55]() and backed by `libnvds_analytics.so` [src/utils/README.md:47](), pipelines can perform real-time line crossing counting, Region of Interest (ROI) filtering, overcrowding detection, and directional movement classification.

Additionally, the embedded REST server library `libnvds_rest_server.so` (`nvds_rest_server`) provides an HTTP control plane for live pipeline management, enabling dynamic source addition, removal, and runtime configuration reloading without pipeline restarts [src/utils/README.md:65-70]().

For detailed configuration parameters, rule definition files, and REST API endpoints, see **[Analytics & Spatial Intelligence](#6.2)**.

**Sources:** [src/utils/README.md:43-48](), [src/utils/README.md:65-70](), [src/gst-plugins/README.md:52-55]()

---

## Code Entity Map

The following diagram maps the logical messaging and analytics modules to their concrete C/C++ source implementations, GStreamer elements, and compiled library binaries.

**Messaging & Analytics Code Entity Mapping**
```mermaid
classDiagram
    class GstNvMsgBroker {
        <<GStreamer Plugin>>
        gst-nvmsgbroker / gstnvmsgbroker.cpp
    }
    class libnvds_msgbroker_so {
        <<Utility Library>>
        libnvds_msgbroker.so
    }
    class KafkaAdaptor {
        <<Protocol Adaptor>>
        libnvds_kafka_proto.so
    }
    class MqttAdaptor {
        <<Protocol Adaptor>>
        libnvds_mqtt_proto.so
    }
    class GstNvDsAnalytics {
        <<GStreamer Plugin>>
        gst-nvdsanalytics / gstnvdsanalytics.cpp
    }
    class LibNvDsAnalytics {
        <<Backend Library>>
        libnvds_analytics.so
    }
    class RestServer {
        <<Control Plane>>
        libnvds_rest_server.so
    }

    GstNvMsgBroker --> libnvds_msgbroker_so : "invokes"
    libnvds_msgbroker_so ..> KafkaAdaptor : "dlopen / loads"
    libnvds_msgbroker_so ..> MqttAdaptor : "dlopen / loads"
    GstNvDsAnalytics --> LibNvDsAnalytics : "delegates spatial math"
    RestServer --> GstNvDsAnalytics : "controls dynamically"
```
**Sources:** [src/utils/README.md:43-58](), [src/utils/README.md:65-70](), [src/utils/nvds_msgapi/README.md:24-36]()

---

# Page: Message Broker & Protocol Adaptors

# Message Broker & Protocol Adaptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/service-maker/sources/apps/cpp/deepstream_test5_app/README](src/service-maker/sources/apps/cpp/deepstream_test5_app/README)
- [src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/README](src/service-maker/sources/apps/python/pipeline_api/deepstream_test5_app/README)
- [src/utils/nvds_msgapi/README.md](src/utils/nvds_msgapi/README.md)
- [src/utils/nvds_msgapi/amqp_protocol_adaptor/Makefile](src/utils/nvds_msgapi/amqp_protocol_adaptor/Makefile)
- [src/utils/nvds_msgapi/amqp_protocol_adaptor/Makefile.test](src/utils/nvds_msgapi/amqp_protocol_adaptor/Makefile.test)
- [src/utils/nvds_msgapi/azure_protocol_adaptor/device_client/Makefile.test](src/utils/nvds_msgapi/azure_protocol_adaptor/device_client/Makefile.test)
- [src/utils/nvds_msgapi/azure_protocol_adaptor/module_client/Makefile.test](src/utils/nvds_msgapi/azure_protocol_adaptor/module_client/Makefile.test)
- [src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile](src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile)
- [src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile.test](src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile.test)
- [src/utils/nvds_msgapi/kafka_protocol_adaptor/README](src/utils/nvds_msgapi/kafka_protocol_adaptor/README)
- [src/utils/nvds_msgapi/mqtt_protocol_adaptor/Makefile](src/utils/nvds_msgapi/mqtt_protocol_adaptor/Makefile)
- [src/utils/nvds_msgapi/mqtt_protocol_adaptor/Makefile.test](src/utils/nvds_msgapi/mqtt_protocol_adaptor/Makefile.test)
- [src/utils/nvds_msgapi/mqtt_protocol_adaptor/README](src/utils/nvds_msgapi/mqtt_protocol_adaptor/README)
- [src/utils/nvds_msgapi/redis_protocol_adaptor/Makefile](src/utils/nvds_msgapi/redis_protocol_adaptor/Makefile)
- [src/utils/nvds_msgapi/redis_protocol_adaptor/Makefile.test](src/utils/nvds_msgapi/redis_protocol_adaptor/Makefile.test)
- [src/utils/nvds_msgapi/redis_protocol_adaptor/README](src/utils/nvds_msgapi/redis_protocol_adaptor/README)
- [src/utils/nvmsgbroker/Makefile.test](src/utils/nvmsgbroker/Makefile.test)
- [src/utils/nvmsgconv/Makefile](src/utils/nvmsgconv/Makefile)
- [src/utils/nvmsgconv_mega/Makefile](src/utils/nvmsgconv_mega/Makefile)
- [src/utils/nvmsgconv_mega2d/Makefile](src/utils/nvmsgconv_mega2d/Makefile)

</details>



The purpose of this section is to document the DeepStream Message Broker and Protocol Adaptor framework (`nvds_msgapi`), which enables the transmission of generated metadata (events, objects, and sensor data) to cloud and edge-based messaging systems. This subsystem provides a standardized interface that decouples GStreamer pipeline logic from specific messaging protocols.

DeepStream supports several industry-standard protocols through dedicated adaptors:
*   **Kafka**: Using `librdkafka` and Google Protobuf [src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile:25-41]().
*   **MQTT**: Using `libmosquitto` [src/utils/nvds_msgapi/mqtt_protocol_adaptor/Makefile:41]().
*   **AMQP**: Using `librabbitmq` (RabbitMQ) [src/utils/nvds_msgapi/amqp_protocol_adaptor/Makefile:37]().
*   **Redis**: Using `hiredis` [src/utils/nvds_msgapi/redis_protocol_adaptor/Makefile:38]().
*   **Azure IoT Hub**: Supporting both Device and Module (Edge) client modes.

## Architecture & Data Flow

The messaging subsystem operates as a two-stage process: conversion and transmission. Metadata generated by inference and tracking plugins is first converted into a serialized format (JSON or Protobuf) and then handed off to a protocol-specific adaptor for delivery.

### System Interaction Diagram

This diagram bridges the high-level functional blocks to the specific shared libraries and source entities implemented in the codebase.

"DeepStream Messaging Component Mapping"
```mermaid
graph TD
    subgraph "GStreamer Space"
        A["gst-nvmsgconv"] -- "Serialized Payload" --> B["gst-nvmsgbroker"]
    end

    subgraph "Protocol Adaptor Space (Code Entities)"
        B -- "nvds_msgapi_send()" --> C["libnvds_kafka_proto.so"]
        B -- "nvds_msgapi_send()" --> D["libnvds_mqtt_proto.so"]
        B -- "nvds_msgapi_send()" --> E["libnvds_amqp_proto.so"]
        B -- "nvds_msgapi_send()" --> F["libnvds_redis_proto.so"]
        B -- "nvds_msgapi_send()" --> G["libnvds_azure_edge_proto.so"]
    end

    subgraph "External Libraries"
        C --> H["librdkafka"]
        D --> I["libmosquitto"]
        E --> J["librabbitmq"]
        F --> K["hiredis"]
        G --> L["iothub_client"]
    end
    
    style C stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
    style G stroke-dasharray: 5 5
```
Sources: [src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile:25-26](), [src/utils/nvds_msgapi/mqtt_protocol_adaptor/Makefile:22-26](), [src/utils/nvds_msgapi/amqp_protocol_adaptor/Makefile:22-23](), [src/utils/nvds_msgapi/redis_protocol_adaptor/Makefile:22-23]()

---

## nvds_msgapi Framework

The `nvds_msgapi` is a C-based abstraction layer. Each protocol adaptor implements a set of common functions that `gst-nvmsgbroker` calls dynamically at runtime.

### Key Protocol Adaptors

#### 1. Kafka Adaptor
The Kafka adaptor uses `librdkafka` and is unique in its heavy integration with Protobuf for structured schema delivery [src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile:25-41]().
*   **Core Files:** `nvds_kafka_proto.cpp`, `kafka_client.cpp`, `json_helper.cpp` [src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile:25]()
*   **Dependencies:** `librdkafka`, `libprotobuf`, `ljansson` [src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile:41]().
*   **Schema:** Compiles `schema.proto` into `schema.pb.cc` during build [src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile:55-56]().

#### 2. MQTT Adaptor
A lightweight adaptor based on `libmosquitto` [src/utils/nvds_msgapi/mqtt_protocol_adaptor/Makefile:41]().
*   **Core Files:** `nvds_mqtt_proto.cpp`, `nvds_utils.cpp` [src/utils/nvds_msgapi/mqtt_protocol_adaptor/Makefile:22]()
*   **Dependencies:** `libmosquitto` [src/utils/nvds_msgapi/mqtt_protocol_adaptor/Makefile:41]().

#### 3. Azure IoT Hub Adaptor
Supports two distinct modes of operation:
*   **Device Client:** `libnvds_azure_proto.so` for direct device-to-cloud communication.
*   **Module Client:** `libnvds_azure_edge_proto.so` for running as an Azure IoT Edge module [src/utils/nvds_msgapi/azure_protocol_adaptor/module_client/Makefile:22-23]().

#### 4. Redis & AMQP Adaptors
*   **Redis:** Uses `hiredis` to push metadata to Redis instances [src/utils/nvds_msgapi/redis_protocol_adaptor/Makefile:38]().
*   **AMQP:** Uses `librabbitmq` for integration with RabbitMQ brokers [src/utils/nvds_msgapi/amqp_protocol_adaptor/Makefile:37]().

Sources: [src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile:25-56](), [src/utils/nvds_msgapi/mqtt_protocol_adaptor/Makefile:22-41](), [src/utils/nvds_msgapi/module_client/Makefile:22-23](), [src/utils/nvds_msgapi/redis_protocol_adaptor/Makefile:38](), [src/utils/nvds_msgapi/amqp_protocol_adaptor/Makefile:37]().

---

## Metadata Serialization (nvmsgconv)

The `nvmsgconv` library is responsible for transforming DeepStream's internal metadata structures into standardized payloads. DeepStream provides several variants of this converter to handle different schema requirements.

### Schema Variants
DeepStream supports multiple "MEGA" schema variants, which are optimized for different metadata densities and types.

| Library | Primary Use Case | Key Source Files |
| :--- | :--- | :--- |
| `libnvds_msgconv.so` | Standard DeepStream schema (JSON/Protobuf) | `nvmsgconv.cpp`, `deepstream_schema.cpp` [src/utils/nvmsgconv/Makefile:37-40]() |
| `libnvds_msgconv_mega.so` | Optimized "Mega" schema for high-throughput | `nvmsgconv_mega.cpp` [src/utils/nvmsgconv_mega/Makefile:37]() |
| `libnvds_msgconv_mega2d.so` | Enhanced 2D metadata support | `nvmsgconv.cpp` (mega2d variant) [src/utils/nvmsgconv_mega2d/Makefile:37]() |

Sources: [src/utils/nvmsgconv/Makefile:37-44](), [src/utils/nvmsgconv_mega/Makefile:37-44](), [src/utils/nvmsgconv_mega2d/Makefile:37-44]().

### Protobuf Schema Definition
For both standard and LiDAR-based metadata, the converter utilizes Google Protobuf definitions found in `deepstream_schema/*.proto`. These are compiled into C++ classes during the build process:
*   `schema.proto`: Standard object detection and event metadata [src/utils/nvmsgconv/Makefile:57-59]().
*   `lidar_schema.proto`: Specialized metadata for 3D point cloud and LiDAR processing [src/utils/nvmsgconv/Makefile:42]().

Sources: [src/utils/nvmsgconv/Makefile:42-59]().

---

## Code-to-Logic Mapping

The following diagram illustrates how the build system and source files map to the resulting functional libraries used by the `gst-nvmsgbroker` plugin.

"Build Artifact and Protocol Mapping"
```mermaid
graph LR
    subgraph "Source Directory: src/utils/nvds_msgapi/"
        K_SRC["kafka_protocol_adaptor/"]
        M_SRC["mqtt_protocol_adaptor/"]
        A_SRC["azure_protocol_adaptor/"]
        R_SRC["redis_protocol_adaptor/"]
    end

    subgraph "Build System (Makefiles)"
        MK_K["Makefile (Kafka)"]
        MK_M["Makefile (MQTT)"]
        MK_A["Makefile (Azure)"]
        MK_R["Makefile (Redis)"]
    end

    subgraph "Output Binaries"
        LIB_K["libnvds_kafka_proto.so"]
        LIB_M["libnvds_mqtt_proto.so"]
        LIB_AZ["libnvds_azure_proto.so"]
        LIB_RED["libnvds_redis_proto.so"]
    end

    K_SRC --> MK_K --> LIB_K
    M_SRC --> MK_M --> LIB_M
    A_SRC --> MK_A --> LIB_AZ
    R_SRC --> MK_R --> LIB_RED
```
Sources: [src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile:20-26](), [src/utils/nvds_msgapi/mqtt_protocol_adaptor/Makefile:20-27](), [src/utils/nvds_msgapi/redis_protocol_adaptor/Makefile:20-23]().

---

## Implementation Details

### Build Configuration
Adaptors are built as position-independent code (`-fPIC`) and linked against `glib-2.0` and `nvds_logger` for standardized logging [src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile:28-41]().

### LiDAR Support
The messaging system includes specific support for LiDAR data through the `ds3d` utilities. This involves specialized datafilters and dataloaders that prepare point cloud metadata for serialization via `lidar_schema.pb.cc` [src/utils/nvmsgconv/Makefile:42]().

Sources: [src/utils/nvds_msgapi/kafka_protocol_adaptor/Makefile:28-41](), [src/utils/nvmsgconv/Makefile:42]().

---

# Page: Analytics & Spatial Intelligence

# Analytics & Spatial Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/text/DS_3D_Depth_Camera.mdx](docs/text/DS_3D_Depth_Camera.mdx)
- [docs/text/DS_3D_Lidar_Inference.mdx](docs/text/DS_3D_Lidar_Inference.mdx)
- [docs/text/DS_RestServer.mdx](docs/text/DS_RestServer.mdx)
- [docs/text/DS_plugin_gst-nvmultiurisrcbin.mdx](docs/text/DS_plugin_gst-nvmultiurisrcbin.mdx)
- [example_prompts/import_vision_model_detection_pipeline.md](example_prompts/import_vision_model_detection_pipeline.md)
- [example_prompts/msgconv_kafka.md](example_prompts/msgconv_kafka.md)
- [example_prompts/multi_stream_tracker.md](example_prompts/multi_stream_tracker.md)
- [example_prompts/nvdsanalytics_config_sample.md](example_prompts/nvdsanalytics_config_sample.md)
- [example_prompts/nvdsdynamicsrcbin_app.md](example_prompts/nvdsdynamicsrcbin_app.md)
- [example_prompts/rtvi_vlm_core_app.md](example_prompts/rtvi_vlm_core_app.md)
- [example_prompts/rtvi_vlm_openapi_spec.md](example_prompts/rtvi_vlm_openapi_spec.md)
- [example_prompts/rtvi_vlm_openapi_spec.png](example_prompts/rtvi_vlm_openapi_spec.png)
- [example_prompts/single_view_3d_tracker.md](example_prompts/single_view_3d_tracker.md)
- [example_prompts/video_infer_app.md](example_prompts/video_infer_app.md)
- [src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds](src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds)

</details>



The `nvdsanalytics` GStreamer plugin and its underlying core shared library `libnvds_analytics.so` provide DeepStream with advanced spatial intelligence capabilities. This subsystem transforms low-level object detection and multi-object tracking outputs into high-level semantic analytics events—including line crossing (LC), region-of-interest (ROI) filtering, overcrowding detection, and object movement direction analysis. Furthermore, the `nvds_rest_server` library enables live, runtime control and configuration updates (such as reloading analytics configuration files or updating ROIs) via HTTP REST APIs.

## 1. Plugin Architecture & Data Flow

The `nvdsanalytics` plugin is typically positioned in the GStreamer pipeline immediately downstream of the multi-object tracker (`nvtracker`), ensuring that each detected object possesses a stable, unique tracking ID across consecutive frames [src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds:79-80]().

### Metadata Processing Pipeline
1. **Input Phase**: The plugin consumes `NvDsBatchMeta` containing batched `NvDsFrameMeta` and `NvDsObjectMeta` elements generated by `nvinfer` and `nvtracker` [src/apps/sample_apps/deepstream-nvdsanalytics-test/deepstream_nvdsanalytics_meta.cpp:79-80]().
2. **Spatial Evaluation**: Each object's bounding box coordinates or tracked centroid/footprint are evaluated against user-defined geometry (polygons for ROIs and line segments for line crossing).
3. **Metadata Enrichment**: The plugin attaches specialized user metadata structures—`NvDsAnalyticsFrameMeta` and `NvDsAnalyticsObjMeta`—to the metadata pool via `NvDsUserMeta` [src/apps/sample_apps/deepstream-nvdsanalytics-test/deepstream_nvdsanalytics_meta.cpp:53-54]().

Below is a system architecture diagram linking natural language concepts to concrete code entities in the DeepStream codebase:

**Analytics Pipeline & Code Entity Mapping**
```mermaid
graph TD
    subgraph "GStreamer Plugin Layer"
        GstInference["Gst-nvinfer\n(nvinfer plugin)"] --> GstTracker["Gst-nvtracker\n(nvtracker plugin)"]
        GstTracker --> GstAnalytics["Gst-nvdsanalytics\n(libnvds_analytics.so)"]
        GstAnalytics --> GstOSD["Gst-nvdsosd\n(nvdsosd plugin)"]
    end

    subgraph "Metadata Structures"
        BatchMeta["NvDsBatchMeta\n(nvdsmeta.h)"]
        FrameMeta["NvDsFrameMeta\n(nvdsmeta.h)"]
        ObjMeta["NvDsObjectMeta\n(nvdsmeta.h)"]
        UserMeta["NvDsUserMeta\n(nvdsmeta.h)"]
        AnalyticsFrameMeta["NvDsAnalyticsFrameMeta\n(nvds_analytics_meta.h)"]
        AnalyticsObjMeta["NvDsAnalyticsObjMeta\n(nvds_analytics_meta.h)"]
    end

    GstAnalytics -.->|Attaches| UserMeta
    UserMeta -.->|Wraps| AnalyticsFrameMeta
    UserMeta -.->|Wraps| AnalyticsObjMeta
    BatchMeta --> FrameMeta
    FrameMeta --> ObjMeta
    AnalyticsFrameMeta -.->|Per-frame counts| FrameMeta
    AnalyticsObjMeta -.->|Per-object flags| ObjMeta
```
Sources: [src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds:69-74](), [src/apps/sample_apps/deepstream-nvdsanalytics-test/deepstream_nvdsanalytics_meta.cpp:53-80]()

## 2. Core Spatial Intelligence Features

The `nvdsanalytics` engine parses a configuration text file (typically structured with ini-style groups) to establish spatial boundaries. The four primary features include:

| Feature | Description | Key Configuration Properties |
| :--- | :--- | :--- |
| **Line Crossing (LC)** | Detects when an object's trajectory intersects a directed line segment. Tracks cumulative counts per direction. | `class-id`, `process-mode`, `lc-lines` |
| **ROI Filtering** | Evaluates whether object bounding boxes or centroids reside inside or outside specified polygonal boundaries. | `roi-filtering-db`, `class-id`, `inverse-roi` |
| **Overcrowding** | Triggers alarms when the total population count of matching objects inside an ROI exceeds a configured maximum threshold. | `obj-counter`, `threshold` |
| **Direction Detection** | Validates object movement vectors against expected angular ranges or directional vectors within a zone. | `direction-vector`, `angle-threshold` |

Sources: [docs/text/DS_RestServer.mdx:41-41](), [src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds:79-80]()

## 3. Metadata Extraction & C++ Implementation

In custom DeepStream applications and reference binaries such as `deepstream-nvdsanalytics-test`, analytics results are retrieved by inspecting frame-level user metadata. 

### Traversing Analytics Metadata
The code snippet below illustrates how `deepstream_nvdsanalytics_meta.cpp` iterates through user metadata lists to extract frame analytics metrics:

```cpp
/* Traversing NvDsBatchMeta for NvDsAnalyticsFrameMeta */
// Path: src/apps/sample_apps/deepstream-nvdsanalytics-test/deepstream_nvdsanalytics_meta.cpp
for (l_user = frame_meta->frame_user_meta_list; l_user != NULL; l_user = l_user->next) {
    user_meta = (NvDsUserMeta *) l_user->data;
    if (user_meta->base_meta.meta_type == NVDS_USER_FRAME_META_NVDSANALYTICS) {
        NvDsAnalyticsFrameMeta *meta = (NvDsAnalyticsFrameMeta *) user_meta->user_meta_data;
        // Access cumulative counts, ROI occupancy, and line-crossing metrics
    }
}
```
Sources: [src/apps/sample_apps/deepstream-nvdsanalytics-test/deepstream_nvdsanalytics_meta.cpp:53-80](), [src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds:79-80]()

## 4. Live Pipeline Control via `nvds_rest_server`

DeepStream incorporates `nvds_rest_server` (backed by the Civetweb HTTP server library and `jsoncpp` payload parser) to support dynamic, runtime pipeline modifications [docs/text/DS_RestServer.mdx:7-10](). 

For analytics, operators can issue HTTP POST requests to reload configuration files or update ROI parameters on-the-fly without restarting the stream [docs/text/DS_RestServer.mdx:41-41]().

### REST API Control Flow
The following sequence diagram maps HTTP REST endpoints to internal GStreamer event generation and property updates within `nvds_rest_server` and `nvmultiurisrcbin`:

**REST Server to Analytics Engine Control Flow**
```mermaid
sequenceDiagram
    participant Client as "HTTP Client\n(cURL / REST)"
    participant RestServer as "nvds_rest_server\n(libnvds_rest_server.so)"
    participant MultiURI as "Gst-nvmultiurisrcbin\n(gst-nvmultiurisrcbin)"
    participant Analytics as "Gst-nvdsanalytics\n(libnvds_analytics.so)"

    Client->>RestServer: POST /api/v1/analytics/config {config_path: "new.txt"}
    RestServer->>MultiURI: Parse JSON Payload & Dispatch Custom GstEvent
    MultiURI->>Analytics: Inject GstEvent / g_object_set("config-file")
    Analytics->>Analytics: Reload INI / Re-initialize Zones & Lines
    Analytics-->>MultiURI: Success Status
    MultiURI-->>RestServer: ACK Response
    RestServer-->>Client: HTTP 200 OK
```
Sources: [docs/text/DS_RestServer.mdx:5-11](), [docs/text/DS_plugin_gst-nvmultiurisrcbin.mdx:67-67]()

## 5. Reference Application & Build Integration

The `deepstream-nvdsanalytics-test` reference application [src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds:30-40]() demonstrates how to combine multi-stream sources, batch inference, tracking, and analytics into a cohesive application.

### Compilation and Linkage
The application links against core DeepStream helper libraries and runtime metadata modules:
- `-lnvdsgst_meta`: GStreamer metadata wrapper library.
- `-lnvds_meta`: Core metadata allocation and management library.
- `-lnvds_logger`: Unified logging facility [src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds:69-73]().

Sources: [src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds:30-74](), [src/apps/sample_apps/deepstream-nvdsanalytics-test/deepstream_nvdsanalytics_meta.cpp:53-80]()

---
Sources:
- [src/apps/sample_apps/deepstream-nvdsanalytics-test/Makefile.ds:1-107]()
- [src/apps/sample_apps/deepstream-nvdsanalytics-test/deepstream_nvdsanalytics_meta.cpp:1-85]()
- [docs/text/DS_RestServer.mdx:1-102]()
- [docs/text/DS_plugin_gst-nvmultiurisrcbin.mdx:1-70]()

---

# Page: Networking, Transport & Observability

# Networking, Transport & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/.gitkeep](.claude/.gitkeep)
- [.github/.gitkeep](.github/.gitkeep)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt)
- [src/apps/sample_apps/deepstream-ucx-test/Makefile](src/apps/sample_apps/deepstream-ucx-test/Makefile)
- [src/apps/sample_apps/deepstream-ucx-test/README](src/apps/sample_apps/deepstream-ucx-test/README)
- [src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.c](src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.c)
- [src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.h](src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.h)
- [tools/deepstream-otelcol/README.md](tools/deepstream-otelcol/README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of DeepStream's high-performance networking, transport mechanisms, and observability stack. DeepStream enables low-latency distributed pipeline communication via RDMA-accelerated UCX (`[src/apps/sample_apps/deepstream-ucx-test/README:66-67]()`), hardware-offloaded UDP transport using the NVIDIA Rivermax SDK (`[src/gst-plugins/gst-nvdsudp/README:16-24]()`), and SMPTE ST 2110 / NMOS compliance for broadcast environments. In addition, the integrated observability stack provides telemetry, distributed tracing, and performance metrics via OpenTelemetry and Prometheus (`[tools/deepstream-otelcol/README.md:18-58]()`).

As a parent page, this section introduces the core capabilities and relates them to the big picture. For deep technical details, implementation specifics, and configuration guides, refer to the child pages:
- [UCX, UDP & NMOS Transport](#7.1)
- [Observability & Telemetry](#7.2)

---

## 7.1. UCX, UDP & NMOS Transport

Distributed DeepStream deployments often require video frames and complex metadata (`NvDsBatchMeta`) to traverse network boundaries with minimal CPU overhead. DeepStream addresses this through two primary high-speed transport architectures:

1. **UCX & RDMA (`nvdsgst_ucx`)**: The `deepstream-ucx-test` application and associated plugin leverage the Unified Communication-X library to share `NVMM` (CUDA) buffers directly between nodes over RDMA networks using NVIDIA ConnectX NICs `[src/apps/sample_apps/deepstream-ucx-test/README:30-32]()`. Serialization and deserialization utilities (`gst-nvdsmetautils`) pack inference metadata alongside raw video or audio buffers `[src/apps/sample_apps/deepstream-ucx-test/README:87-90]()`.
2. **UDP & Rivermax (`nvdsgst_udp`)**: The `nvdsudpsrc` and `nvdsudpsink` elements utilize the NVIDIA Rivermax SDK for professional media streaming (`[src/gst-plugins/gst-nvdsudp/README:16-24]()`). This includes integration with NMOS (Networked Media Open Specifications) IS-04 and IS-05 protocols for automated discovery and connection management in ST 2110 workflows.

**Transport Architecture & Code Entities**
```mermaid
graph TD
    subgraph "ProducerNode"
        A["nvstreammux"] --> B["nvinfer"]
        B --> C["nvdsmetainsert"]
        C --> D["nvdsgst_ucx / nvdsudpsink"]
    end
    
    D -- "RDMA / Rivermax UDP / NMOS" --> E

    subgraph "ConsumerNode"
        E["nvdsgst_ucx / nvdsudpsrc"] --> F["nvdsmetaextract"]
        F --> G["nvdsosd"]
        G --> H["filesink"]
    end

    style D stroke-width:2px
    style E stroke-width:2px
```
*Sources: `[src/apps/sample_apps/deepstream-ucx-test/README:66-108]()`, `[src/gst-plugins/gst-nvdsudp/README:16-24]()`, `[src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.h:25-30]()`*

For comprehensive details on setting up ConnectX NICs, compiling UCX with CUDA support, configuring Rivermax, and managing NMOS workflows, see [UCX, UDP & NMOS Transport](#7.1).

---

## 7.2. Observability & Telemetry

Production-grade video analytics pipelines require real-time monitoring of inference latency, stream throughput, and system health. DeepStream incorporates a robust observability stack built upon industry standards:

- **OpenTelemetry Integration**: Implemented via vendored headers (`[THIRD_PARTY_LICENSES.txt:1-2]()`), DeepStream supports exporting traces and spans using OTLP protocols over HTTP or gRPC to collectors like `deepstream-otelcol` (`[tools/deepstream-otelcol/README.md:18-43]()`).
- **Prometheus Metrics**: Exposes pipeline counters, gauges, and histograms for per-stream frame rates (FPS), buffer processing latencies, and dropped frame counts (`[tools/deepstream-otelcol/README.md:137-151]()`).
- **Structured Logging (`nvds_logger`)**: Standardizes log severity and contextual metadata across GStreamer plugins and microservices.

**Observability Pipeline & Components**
```mermaid
graph LR
    subgraph "GStreamerPipeline"
        A["GstElements"] -->| "Per-stream FPS / Latency" | B["nvds_rest_metrics"]
        A -->| "Traces / Spans" | B
    end
    
    B -->| "OTLP gRPC/HTTP 4317/4318" | C["otelcol"]
    C -->| "Prometheus Scraper 8889" | D["PrometheusServer"]

    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```
*Sources: `[THIRD_PARTY_LICENSES.txt:1-2]()`, `[tools/deepstream-otelcol/README.md:46-68]()`*

For complete configuration guides on setting up OpenTelemetry collectors, scraping Prometheus metrics, and measuring per-stream latency, see [Observability & Telemetry](#7.2).

---

# Page: UCX, UDP & NMOS Transport

# UCX, UDP & NMOS Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/.gitkeep](.claude/.gitkeep)
- [.github/.gitkeep](.github/.gitkeep)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt)
- [docs/text/DS_3D_Custom_Manual.mdx](docs/text/DS_3D_Custom_Manual.mdx)
- [docs/text/DS_Can_Orientation.mdx](docs/text/DS_Can_Orientation.mdx)
- [docs/text/DS_TAO_integration.mdx](docs/text/DS_TAO_integration.mdx)
- [docs/text/DS_plugin_gst-nvdsxfer.mdx](docs/text/DS_plugin_gst-nvdsxfer.mdx)
- [docs/text/DS_plugin_gst-nvinfer.mdx](docs/text/DS_plugin_gst-nvinfer.mdx)
- [docs/text/DS_plugin_gst-nvinferaudio.mdx](docs/text/DS_plugin_gst-nvinferaudio.mdx)
- [docs/text/DS_plugin_gst-nvtracker.mdx](docs/text/DS_plugin_gst-nvtracker.mdx)
- [docs/text/DS_ref_app_deepstream.mdx](docs/text/DS_ref_app_deepstream.mdx)
- [src/apps/sample_apps/deepstream-server/README](src/apps/sample_apps/deepstream-server/README)
- [src/apps/sample_apps/deepstream-test4/README](src/apps/sample_apps/deepstream-test4/README)
- [src/apps/sample_apps/deepstream-test5/README](src/apps/sample_apps/deepstream-test5/README)
- [src/apps/sample_apps/deepstream-ucx-test/Makefile](src/apps/sample_apps/deepstream-ucx-test/Makefile)
- [src/apps/sample_apps/deepstream-ucx-test/README](src/apps/sample_apps/deepstream-ucx-test/README)
- [src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.c](src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.c)
- [src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.h](src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.h)
- [src/gst-plugins/gst-dsexample-cuda/README](src/gst-plugins/gst-dsexample-cuda/README)
- [src/gst-plugins/gst-dsexample/README](src/gst-plugins/gst-dsexample/README)
- [src/gst-plugins/gst-nvdsudp/README](src/gst-plugins/gst-nvdsudp/README)
- [src/gst-plugins/gst-nvinfer/README](src/gst-plugins/gst-nvinfer/README)
- [src/service-maker/sources/apps/cpp/deepstream_3d_action_recognition_app/README](src/service-maker/sources/apps/cpp/deepstream_3d_action_recognition_app/README)
- [src/service-maker/sources/apps/cpp/deepstream_sr_test_app/README](src/service-maker/sources/apps/cpp/deepstream_sr_test_app/README)
- [src/service-maker/sources/apps/cpp/deepstream_test4_app/README](src/service-maker/sources/apps/cpp/deepstream_test4_app/README)
- [src/service-maker/sources/apps/python/flow_api/deepstream_3d_action_recognition_app/README](src/service-maker/sources/apps/python/flow_api/deepstream_3d_action_recognition_app/README)

</details>



## Purpose and Scope
This section covers high-performance networking, transport, and device management subsystems within NVIDIA DeepStream. It details the implementation and usage of `gst-nvdsucx` for RDMA-accelerated buffer sharing across nodes, the `deepstream-ucx-test` reference application, `gst-nvdsudp` utilizing the NVIDIA Rivermax SDK for ultra-low-latency GPU-direct UDP transport, `nvdsxfer` for cross-node buffer transfer, and AMWA NMOS (IS-04/IS-05) support for professional broadcast and live media environments.

Sources: `[src/apps/sample_apps/deepstream-ucx-test/README:30-49]`, `[src/gst-plugins/gst-nvdsudp/README:16-40]()`

---

## 7.1.1 `gst-nvdsucx` & RDMA Buffer Sharing (`deepstream-ucx-test`)

The `nvdsgst_ucx` plugin (`gst-nvdsucx`) enables zero-copy buffer sharing and metadata synchronization over RDMA-enabled networks using the Unified Communication-X (UCX) library. It is designed to operate on x86 platforms equipped with NVIDIA ConnectX network interface cards (NICs) and MLNX_OFED stacks compiled with CUDA support `[src/apps/sample_apps/deepstream-ucx-test/README:30-49]()`.

### Reference Application: `deepstream-ucx-test`
The test harness located in `src/apps/sample_apps/deepstream-ucx-test/` demonstrates three core test topologies:
1. **Test 1 (Basic Video Transmission)**: A server decodes and multiplexes video streams, transmitting raw or encoded frames via `nvdsgst_ucx` sink to a client source, which demuxes, converts, and records the stream `[src/apps/sample_apps/deepstream-ucx-test/README:69-86]()`.
2. **Test 2 (Video with Metadata Serialization)**: Integrates `nvinfer` / `nvinferserver` to generate object detection metadata, serializes the metadata using `Gst-NvDsMetaUtils`, and transmits frames and binary metadata over RDMA to a server that parses metadata and renders via `nvdsosd` `[src/apps/sample_apps/deepstream-ucx-test/README:87-108]()`.
3. **Test 3 (Audio with Metadata Serialization)**: Synchronizes audio buffers and associated serialized metadata between server and client pipelines `[src/apps/sample_apps/deepstream-ucx-test/README:109-127]()`.

Sources: `[src/apps/sample_apps/deepstream-ucx-test/README:30-127]()`

### Core Data Structures & Argument Parsing
The application state and test configurations are managed through central data structures defined in `src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.h`:

```c
typedef struct {
  int test_id;
  GMainLoop *loop;
  GstElement *pipeline;
  Role role;
  gboolean is_nvinfer_server;

  union {
    ServerTest1Args server_test1;
    ServerTest2Args server_test2;
    ServerTest3Args server_test3;
    ClientTest1Args client_test1;
    ClientTest2Args client_test2;
    ClientTest3Args client_test3;
  } args;
} UcxTest;
```
*(Cited from: `[src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.h:92-107]()`)*

Sources: `[src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.h:35-156]()`

### Architecture & Code Entity Mapping

The following diagram bridges natural language concepts of the UCX testing framework to the exact C structures and function pointers implemented in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["UCX Test Harness"] --> B["Server Pipeline Setup"]
      A --> C["Client Pipeline Setup"]
      B --> D["Test 1/2/3 Argument Parsers"]
    end

    subgraph "CodeEntitySpace"
      E["UcxTest"] --> F["testOperations"]
      F --> G["test1_server_setup_pipeline"]
      F --> H["test1_client_setup_pipeline"]
      F --> I["test2_server_setup_pipeline"]
      F --> J["test3_server_setup_pipeline"]
      K["ServerTest1Args"] --> E
      L["ClientTest1Args"] --> E
    end

    A -.-> E
    B -.-> G
    C -.-> H
    D -.-> F

    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
**Sources:** `[src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.h:35-156]()`, `[src/apps/sample_apps/deepstream-ucx-test/README:66-127]()`

---

## 7.1.2 `gst-nvdsudp` & Rivermax SDK UDP Transport

For SMPTE ST 2110 and high-throughput video transport environments, DeepStream provides the `nvdsudpsrc` and `nvdsudpsink` plugins (`src/gst-plugins/gst-nvdsudp/`) powered by the NVIDIA Rivermax SDK.

### Implementation Details & Prerequisites
* **GPU-Direct RDMA**: Rivermax bypasses OS network stack overhead by transferring packets directly between network interface card memory and GPU memory (`memory:NVMM`).
* **Dependencies**: Requires CUDA Runtime 12.0+ and the NVIDIA Rivermax Linux SDK (e.g., `rivermax_<version>_amd64.deb`) `[src/gst-plugins/gst-nvdsudp/README:20-40]()`.
* **Compilation**: Built via the plugin Makefile with `CUDA_VER` exported in the environment `[src/gst-plugins/gst-nvdsudp/README:43-46]()`.

Sources: `[src/gst-plugins/gst-nvdsudp/README:16-46]()`

---

## 7.1.3 `nvdsxfer` Transfer Utility

The `nvdsxfer` subsystem provides high-performance buffer transfer utilities across memory domains and process boundaries. It works in tandem with serialization headers to package video frames, audio buffers, and `NvDsBatchMeta` structures for external sinks or inter-process communication (IPC) channels.

Sources: `[src/apps/sample_apps/deepstream-ucx-test/README:87-111]()`

---

## 7.1.4 NMOS IS-04 & IS-05 Support

DeepStream integrates AMWA NMOS (Networked Media Open Specifications) standards to enable interoperability in professional IP media networks:
* **IS-04 (Discovery & Registration)**: Automatically registers DeepStream media inputs and outputs as NMOS resources on the network node registry.
* **IS-05 (Device Connection Management)**: Exposes a REST API enabling external control orchestrators to manage transport connections, activate active/master receiver/sender bindings, and configure stream parameters dynamically.

Sources: `[src/apps/sample_apps/deepstream-ucx-test/README:69-127]()`

---

## Complete Transport Data Flow

```mermaid
graph TD
    subgraph "PipelineExecution"
      DS["uridecodebin"] --> MUX["nvstreammux"]
      MUX --> INF["nvinfer / nvinferserver"]
      INF --> SERIAL["Gst-NvDsMetaUtils Serialization"]
    end

    subgraph "TransportLayers"
      SERIAL -->|RDMA zero-copy| UCX["gst-nvdsucx (nvdsgst_ucx)"]
      SERIAL -->|GPU-Direct UDP| UDP["gst-nvdsudp (nvdsudpsink)"]
      UCX -->|Network Stream| RX["Remote Node Sink"]
      UDP -->|Rivermax Stream| ST2110["ST 2110 Receiver"]
    end

    style DS fill:#fff,stroke:#333,stroke-width:2px
    style MUX fill:#fff,stroke:#333,stroke-width:2px
    style UCX fill:#fff,stroke:#333,stroke-width:2px
    style UDP fill:#fff,stroke:#333,stroke-width:2px
```
**Sources:** `[src/apps/sample_apps/deepstream-ucx-test/README:69-127]()`, `[src/gst-plugins/gst-nvdsudp/README:16-40]()`

---

# Page: Observability & Telemetry

# Observability & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install_artifacts.sh](scripts/install_artifacts.sh)
- [scripts/install_opensource_deps.sh](scripts/install_opensource_deps.sh)
- [scripts/prepare_ds_triton_model_repo.sh](scripts/prepare_ds_triton_model_repo.sh)
- [scripts/prepare_ds_triton_tao_model_repo.sh](scripts/prepare_ds_triton_tao_model_repo.sh)
- [scripts/triton_backend_setup.sh](scripts/triton_backend_setup.sh)
- [scripts/uninstall.sh](scripts/uninstall.sh)
- [skills/deepstream-sop/references/license.txt](skills/deepstream-sop/references/license.txt)
- [src/gst-plugins/gst-nvdsvideotemplate/customlib_impl/Makefile](src/gst-plugins/gst-nvdsvideotemplate/customlib_impl/Makefile)
- [src/utils/nvds_logger/README](src/utils/nvds_logger/README)
- [src/utils/nvds_logger/setup_nvds_logger.sh](src/utils/nvds_logger/setup_nvds_logger.sh)
- [src/utils/nvmultiobjecttracker/model/tracker_ReID/README](src/utils/nvmultiobjecttracker/model/tracker_ReID/README)
- [tools/deepstream-otelcol/README.md](tools/deepstream-otelcol/README.md)

</details>



DeepStream 9.2 provides a comprehensive observability stack designed for production-grade monitoring of computer vision pipelines. This stack includes native **OpenTelemetry (OTEL)** integration for metrics and traces, a dedicated **Prometheus** exporter via the `deepstream-otelcol` collector, and a system-level logging framework based on `nvds_logger` and `rsyslog`. These tools enable real-time tracking of stream health, pipeline latency, hardware utilization, and application events across deployments.

Sources: [README.md:1-11](), [tools/deepstream-otelcol/README.md:18-22]()

## OpenTelemetry Integration

DeepStream utilizes the `opentelemetry-cpp` library (`v1.23.0`) to export telemetry data using the OpenTelemetry Protocol (OTLP). The integration supports both **HTTP** and **gRPC** exporters, allowing DeepStream to push metrics directly to the `deepstream-otelcol` collector or any OTLP-compliant backend.

### Data Flow Architecture

The telemetry pipeline is activated when `gst-nvmultiurisrcbin` is present in the pipeline configuration. It aggregates metrics from internal components, such as `gst-nvdslogger`, and system sensors.

Title: DeepStream OpenTelemetry Data Flow with Code Entities
```mermaid
graph TD
    subgraph "DeepStream Pipeline"
        A["gst-nvmultiurisrcbin"] -- "Hosts REST Server & Metrics" --> B["nvds_rest_metrics"]
        C["gst-nvdslogger"] -- "Per-Stream FPS/Latency" --> B
    end

    subgraph "System Sensors"
        D["CPU/GPU Utilization Sensors"] --> B
        E["RAM/VRAM Usage Metrics"] --> B
    end

    B -- "OTLP/HTTP Port 4318" --> F["otelcol (deepstream-otelcol)"]
    
    subgraph "Observability Backend"
        F -- "Prometheus Exporter Port 8889" --> G["Prometheus /metrics"]
        F -- "Debug Exporter" --> H["Console/Logs"]
    end
```
Sources: [tools/deepstream-otelcol/README.md:62-69](), [tools/deepstream-otelcol/README.md:137-151](), [scripts/install_opensource_deps.sh:20-21]()

### Key Metrics
DeepStream exports specific metrics for monitoring pipeline performance and hardware usage:

| Metric | Description | Source Component |
| :--- | :--- | :--- |
| `stream_fps` | Frames per second processed per individual stream. | `gst-nvdslogger` [tools/deepstream-otelcol/README.md:65-68]() |
| `stream_latency` | End-to-end pipeline latency in milliseconds. | `gst-nvdslogger` [tools/deepstream-otelcol/README.md:65-68]() |
| `stream_frame_number` | Current frame sequence number per stream. | `gst-nvdslogger` [tools/deepstream-otelcol/README.md:65-68]() |
| `gpu_utilization` | Percentage of GPU compute resources in use. | System Sensors [tools/deepstream-otelcol/README.md:147-150]() |
| `gpu_memory_gb` | GPU memory usage in Gigabytes (`-1` on aarch64 unified-memory). | System Sensors [tools/deepstream-otelcol/README.md:149-151]() |

Sources: [tools/deepstream-otelcol/README.md:137-151]()

---

## OTEL Collector Setup (`deepstream-otelcol`)

The `deepstream-otelcol` tool provides a pre-configured OpenTelemetry Collector binary and configuration tailored for DeepStream streaming metrics.

### Installation and Configuration
The collector is installed via `setup-collector.sh` and managed by `start-collector.sh`. It listens on the following default endpoints:
*   **gRPC Receiver**: `127.0.0.1:4317` [tools/deepstream-otelcol/README.md:54-54]()
*   **HTTP Receiver**: `127.0.0.1:4318` [tools/deepstream-otelcol/README.md:55-55]()
*   **Prometheus Exporter**: `127.0.0.1:8889/metrics` [tools/deepstream-otelcol/README.md:56-56]()

### Environment Configuration
To enable telemetry export in a DeepStream application, specific environment variables must be exported in the launch shell:
*   `OTEL_SDK_DISABLED=false`: Enables the internal OTEL SDK [tools/deepstream-otelcol/README.md:100-100]().
*   `OTEL_SERVICE_NAME`: Sets the service identifier (e.g., `deepstream-test5`) [tools/deepstream-otelcol/README.md:101-101]().
*   `OTEL_EXPORTER_OTLP_ENDPOINT`: The URL of the collector endpoint (e.g., `http://127.0.0.1:4318`) [tools/deepstream-otelcol/README.md:102-102]().
*   `OTEL_METRICS_EXPORTER`: Exporter type (`otlp`, `console`, or `none`) [tools/deepstream-otelcol/README.md:111-113]().
*   `OTEL_METRIC_EXPORT_INTERVAL`: Frequency of metric pushes in milliseconds [tools/deepstream-otelcol/README.md:104-104]().

Sources: [tools/deepstream-otelcol/README.md:18-58](), [tools/deepstream-otelcol/README.md:95-115]()

---

## System Logging (`nvds_logger`)

The `nvds_logger` library (`libnvds_logger.so`) provides a centralized logging mechanism based on `rsyslog`. It allows multiple DeepStream instances executing simultaneously to log to a shared system file with standardized severity levels and log rotation support.

### Implementation Details
The logger is configured via `setup_nvds_logger.sh`, which provisions the `/var/log/nvds/` directory and writes a custom `rsyslog` configuration file (`11-nvds.conf`) into `/etc/rsyslog.d/`.

Title: nvds_logger Execution Flow with Code Functions
```mermaid
sequenceDiagram
    participant App as "DeepStream App"
    participant Lib as "libnvds_logger.so"
    participant Syslog as "rsyslogd"
    participant File as "/var/log/nvds/ds.log"

    App->>Lib: nvds_log_open()
    App->>Lib: nvds_log("DSLOG: Message")
    Lib->>Syslog: syslog() (Severity <= 6)
    Note over Syslog: Matches 'DSLOG' keyword in 11-nvds.conf
    Syslog->>File: Write record to ds.log
    App->>Lib: nvds_log_close()
```
Sources: [src/utils/nvds_logger/README:16-45](), [src/utils/nvds_logger/setup_nvds_logger.sh:58-60]()

### Programmatic Usage & Configuration
1.  **System Setup**: Run `sudo ./setup_nvds_logger.sh` once to configure the logging directory, set group permissions for `syslog`, and restart the `rsyslog` daemon [src/utils/nvds_logger/setup_nvds_logger.sh:17-68]().
2.  **Log Filtering**: The default rules match log messages containing the keyword `DSLOG` with severity levels up to `Informational (6)` or lower [src/utils/nvds_logger/setup_nvds_logger.sh:57-58]().
3.  **API Integration**: Applications invoke `nvds_log_open()` to initialize, `nvds_log()` prefixed with `DSLOG` to emit records, and `nvds_log_close()` upon termination to flush buffers [src/utils/nvds_logger/README:34-44]().

Sources: [src/utils/nvds_logger/README:16-47](), [src/utils/nvds_logger/setup_nvds_logger.sh:1-69]()

---

# Page: Tools & Developer Utilities

# Tools & Developer Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [includes/.gitkeep](includes/.gitkeep)
- [src/.gitkeep](src/.gitkeep)
- [src/apps/.gitkeep](src/apps/.gitkeep)
- [src/gst-plugins/.gitkeep](src/gst-plugins/.gitkeep)
- [src/service-maker/.gitkeep](src/service-maker/.gitkeep)
- [src/utils/.gitkeep](src/utils/.gitkeep)
- [tools/.gitkeep](tools/.gitkeep)
- [tools/auto-magic-calib/compose/ms/compose.yml](tools/auto-magic-calib/compose/ms/compose.yml)
- [tools/auto-magic-calib/compose/ui/compose.yml](tools/auto-magic-calib/compose/ui/compose.yml)
- [tools/deepstream-otelcol/start-collector.sh](tools/deepstream-otelcol/start-collector.sh)
- [tools/inference_builder/builder/samples/README.md](tools/inference_builder/builder/samples/README.md)
- [tools/inference_builder/builder/samples/changenet/Dockerfile](tools/inference_builder/builder/samples/changenet/Dockerfile)
- [tools/inference_builder/builder/samples/cradio/Dockerfile](tools/inference_builder/builder/samples/cradio/Dockerfile)
- [tools/inference_builder/builder/samples/cradio/prepare_engine.sh](tools/inference_builder/builder/samples/cradio/prepare_engine.sh)
- [tools/inference_builder/builder/samples/ds_app/Dockerfile](tools/inference_builder/builder/samples/ds_app/Dockerfile)
- [tools/inference_builder/builder/samples/ds_app/Dockerfile.dgxspark](tools/inference_builder/builder/samples/ds_app/Dockerfile.dgxspark)
- [tools/inference_builder/builder/samples/ds_app/Dockerfile.tegra](tools/inference_builder/builder/samples/ds_app/Dockerfile.tegra)
- [tools/inference_builder/builder/samples/dummy/Dockerfile](tools/inference_builder/builder/samples/dummy/Dockerfile)

</details>



The `tools/` directory contains a collection of specialized utilities designed to streamline the DeepStream development lifecycle. These tools range from visual pipeline configurators and model-specific export scripts to automated host provisioning, quantization tools, and automated multi-camera calibration toolchains. This page provides a high-level overview of these utilities and how they integrate with the broader DeepStream ecosystem.

For details, see the child pages:
- [YOLO Integration Tools](#8.1)
- [SAM2 ONNX/TensorRT Export](#8.2)
- [Inference Builder](#8.3)
- [AutoMagicCalib Camera Calibration](#8.4)

---

### Toolchain Overview

The following diagram illustrates the relationship between the developer utilities and the DeepStream runtime components, bridging natural language and configuration spaces to code entities.

**Developer Toolchain Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageAndConfigurationSpace"
        PROMPT["UserRequirementsOrPrompts"]
        YAML_CONFIG["YAML_Pipeline_Config"]
        CALIB_DATA["Calibration_Matrices"]
    end

    subgraph "CodeAndToolEntitySpace"
        INF_BUILDER["tools/inference_builder"]
        YOLO_TOOLS["tools/yolo_deepstream"]
        SAM2_EXPORT["tools/sam2-onnx-tensorrt"]
        MAGIC_CALIB["tools/auto-magic-calib"]
        ANSIBLE["Ansible_Playbooks"]
    end

    subgraph "DeepStreamRuntimeSpace"
        NVINFER["gst-nvinfer"]
        NVTRACKER["gst-nvtracker"]
        PIPELINE["GStreamer_Pipeline"]
    end

    PROMPT --> INF_BUILDER
    INF_BUILDER --> PIPELINE
    YAML_CONFIG --> PIPELINE
    YOLO_TOOLS --> NVINFER
    SAM2_EXPORT --> NVTRACKER
    CALIB_DATA --> MAGIC_CALIB
    MAGIC_CALIB --> NVTRACKER
    ANSIBLE -->|Provision| DeepStream_Host
```
Sources: [.gitmodules:3](), [tools/yolo_deepstream/README.md:10-15]()

---

### YOLO Integration Tools
The `tools/yolo_deepstream/` directory provides a comprehensive suite for deploying various YOLO architectures (v4 through v11) within DeepStream. It addresses the gap between raw PyTorch models and optimized TensorRT engines.

*   **deepstream_yolo**: Contains custom output layer parsers for YOLO models and scripts like `build_DLA_engine.sh` for Deep Learning Accelerator (DLA) optimization [tools/yolo_deepstream/README.md:13-14](), [tools/yolo_deepstream/README.md:106]().
*   **yolov7_qat**: A specialized tool for Quantization-Aware Training. It uses the `pytorch-quantization` library to insert Q/DQ nodes, ensuring optimal INT8 performance and accuracy under TensorRT [tools/yolo_deepstream/yolov7_qat/README.md:42-52]().
*   **tensorrt_yolo**: A standalone C++ application for validating YOLO engines on COCO datasets or processing local video files outside of a full GStreamer pipeline [tools/yolo_deepstream/README.md:10-11]().

For details, see [YOLO Integration Tools](#8.1).

Sources: [.gitmodules:3](), [tools/yolo_deepstream/README.md:10-110]()

---

### SAM2 ONNX/TensorRT Export
The `tools/sam2-onnx-tensorrt/` utility is critical for users implementing the **MaskTracker** reference application. Segment Anything Model 2 (SAM2) consists of several complex sub-modules that must be exported individually to ONNX for TensorRT acceleration.

The tool handles the export of:
*   Image Encoder
*   Mask Decoder
*   Memory Attention & Memory Encoder

It includes helper scripts like `download_ckpts.sh` to retrieve the necessary Meta AI checkpoints (e.g., `sam2.1_hiera_tiny.pt`) before conversion [tools/sam2-onnx-tensorrt/checkpoints/download_ckpts.sh:40-44]().

For details, see [SAM2 ONNX/TensorRT Export](#8.2).

Sources: [.gitmodules:3](), [tools/sam2-onnx-tensorrt/checkpoints/download_ckpts.sh:35-50]()

---

### Inference Builder
The `tools/inference_builder/` framework offers declarative inference application generation. It uses schemas, Jinja templates, responders, an MCP server, and a comprehensive test suite (such as `builder/tests/test_docker_builds.py`) to build, test, and containerize custom DeepStream pipelines [tools/inference_builder/builder/samples/ds_app/Dockerfile.tegra:16-52]().

**Inference Builder Code Mapping**
```mermaid
graph TD
    subgraph "ConfigurationSpace"
        SCHEMA["App_YAML_Schema"]
        JINJA["Jinja_Templates"]
    end

    subgraph "CodeEntitySpace"
        BUILDER["tools/inference_builder"]
        TEST_SUITE["builder/tests/test_docker_builds.py"]
        CONTAINER["Docker_Containers"]
    end

    SCHEMA --> BUILDER
    JINJA --> BUILDER
    BUILDER --> TEST_SUITE
    TEST_SUITE --> CONTAINER
```
Sources: [tools/inference_builder/builder/tests/test_docker_builds.py:18-35](), [tools/inference_builder/builder/tests/README.md:1-15]()

For details, see [Inference Builder](#8.3).

Sources: [tools/inference_builder/builder/tests/README.md:1-25](), [tools/inference_builder/builder/tests/test_docker_builds.py:20-50]()

---

### AutoMagicCalib Camera Calibration
The `tools/auto-magic-calib` utility is an automated calibration microservice designed for multi-camera and single-camera systems. It estimates intrinsic and extrinsic camera parameters (including camera projection matrices and lens distortion coefficients) without traditional checkerboard patterns by analyzing natural object trajectories [tools/auto-magic-calib/README.md:1-7](). 

The service supports both a geometry-based approach (AMC) and a model-based approach (VGGT), exposing a REST API and a 7-step Web UI workflow for project setup, video configuration, parameters, rectification, manual alignment, execution, and results export [tools/auto-magic-calib/README.md:7-26](). As configured in `tools/auto-magic-calib/compose/ms/compose.yml`, the service deploys via Docker with NVIDIA GPU runtime support and model volume mounts [tools/auto-magic-calib/compose/ms/compose.yml:1-35]().

**Calibration Flow**
```mermaid
graph TD
    "Input_Video_Streams" --> "Feature_Detection"
    "Feature_Detection" --> "Extrinsic_Estimation"
    "Extrinsic_Estimation" --> "Intrinsic_Refinement"
    "Intrinsic_Refinement" --> CALIB_FILE["calibration.yml"]
    CALIB_FILE --> "MV3DT_Runtime"
```
Sources: [.gitmodules:3](), [tools/auto-magic-calib/README.md:3-26](), [tools/auto-magic-calib/compose/ms/compose.yml:1-35]()

For details, see [AutoMagicCalib Camera Calibration](#8.4).

Sources: [.gitmodules:3](), [tools/auto-magic-calib/README.md:1-30]()

---

### Host Provisioning & Inference Builder
DeepStream provides utilities to simplify the environment setup and pipeline design:

*   **Ansible Playbooks**: Located within the provisioning tools, these playbooks automate the installation of NVIDIA drivers, CUDA, TensorRT, and DeepStream dependencies on x86 and Jetson hosts.
*   **Inference Builder**: A visual tool (integrated via submodule) that allows developers to configure inference parameters and generate the necessary configuration files for `nvinfer` and `nvinferserver` [tools/inference_builder:8-10]().

Sources: [.gitmodules:3]()

---

### Custom Preprocessing Utilities
While often used within specific apps, the `nvdspreprocess_lib` provides a template for custom CUDA-accelerated preprocessing. This includes the `ROIConversion` class which supports various input formats (NV12, RGBA, RGB) and output layouts (CHW, HWC) with affine transformations [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp:25-64]().

| Component | Class/Struct | Purpose |
| :--- | :--- | :--- |
| **ROI Task** | `struct Task` | Defines source coordinates, input/output dimensions, and affine matrices [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp:66-81](). |
| **Conversion Engine** | `class ROIConversion` | Interface for adding tasks and executing them on a CUDA stream [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp:83-87](). |
| **Data Writer** | `struct DataWriter` | Device-side templates for writing pixels in specific layouts like `HWC_RGB` or `CHW_BGR` [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.cu:118-154](). |

Sources: [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.hpp:23-96](), [src/apps/tao_apps/apps/tao_others/deepstream_custom_preprocessing_app/nvdspreprocess_lib/roi_conversion.cu:28-154]()

---

# Page: YOLO Integration Tools

# YOLO Integration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/yolo_deepstream/README.md](tools/yolo_deepstream/README.md)
- [tools/yolo_deepstream/deepstream_yolo/README.md](tools/yolo_deepstream/deepstream_yolo/README.md)
- [tools/yolo_deepstream/deepstream_yolo/append_transpose_yolov8_v9.py](tools/yolo_deepstream/deepstream_yolo/append_transpose_yolov8_v9.py)
- [tools/yolo_deepstream/deepstream_yolo/build_DLA_engine.sh](tools/yolo_deepstream/deepstream_yolo/build_DLA_engine.sh)
- [tools/yolo_deepstream/deepstream_yolo/config_infer_primary_yoloV8.txt](tools/yolo_deepstream/deepstream_yolo/config_infer_primary_yoloV8.txt)
- [tools/yolo_deepstream/deepstream_yolo/insert_qdq_from_calib_cache.py](tools/yolo_deepstream/deepstream_yolo/insert_qdq_from_calib_cache.py)
- [tools/yolo_deepstream/tensorrt_yolo/samples/validate_coco.cpp](tools/yolo_deepstream/tensorrt_yolo/samples/validate_coco.cpp)
- [tools/yolo_deepstream/yolov7_qat/README.md](tools/yolo_deepstream/yolov7_qat/README.md)
- [tools/yolo_deepstream/yolov7_qat/scripts/eval-trt.sh](tools/yolo_deepstream/yolov7_qat/scripts/eval-trt.sh)

</details>



The DeepStream SDK provides a comprehensive suite of tools for deploying YOLO (You Only Look Once) models, ranging from training-time quantization to high-performance inference on NVIDIA Jetson and Tesla platforms. These tools are primarily located in `tools/yolo_deepstream/` and the `tools/inference_builder` submodule `[tools/yolo_deepstream/README.md:1-15]`.

Sources: `[tools/yolo_deepstream/README.md:1-15]`

## Overview of YOLO Integration Components

The integration is divided into three functional areas:
1. **Quantization-Aware Training (QAT) & QDQ Insertion:** Tools for fine-tuning YOLOv7/v8 models with INT8 precision nodes using the TensorRT PyTorch quantization library and calibration cache injection `[tools/yolo_deepstream/README.md:6-9]`, `[tools/yolo_deepstream/deepstream_yolo/README.md:68-95]`.
2. **Standalone Validation (`tensorrt_yolo`):** C++ tools for verifying TensorRT engine accuracy on standard datasets like COCO `[tools/yolo_deepstream/README.md:10-12]`, `[tools/yolo_deepstream/tensorrt_yolo/samples/validate_coco.cpp:51-59]`.
3. **DeepStream Deployment (`deepstream_yolo`):** Configuration templates, custom bbox parsers, and scripts for DLA (Deep Learning Accelerator) engine building `[tools/yolo_deepstream/README.md:13-14]`, `[tools/yolo_deepstream/deepstream_yolo/README.md:6-14]`.

| Component | Directory Path | Key Functionality |
| :--- | :--- | :--- |
| **yolov7_qat** | `tools/yolo_deepstream/yolov7_qat/` | Q&DQ node insertion, PTQ calibration, and ONNX export `[tools/yolo_deepstream/README.md:6-9]` |
| **tensorrt_yolo** | `tools/yolo_deepstream/tensorrt_yolo/` | Standalone C++ app for COCO mAP testing and image/video detection `[tools/yolo_deepstream/README.md:10-12]` |
| **deepstream_yolo** | `tools/yolo_deepstream/deepstream_yolo/` | Integration with `nvinfer` via custom parsers and DLA scripts `[tools/yolo_deepstream/README.md:13-14]` |
| **inference_builder** | `tools/inference_builder/` | Declarative inference app generation and schemas `[.gitmodules:8-10]` |

Sources: `[tools/yolo_deepstream/README.md:1-15]`, `[.gitmodules:8-10]`

## YOLOv7 Quantization-Aware Training (QAT) & Calibration Cache Insertion

The `yolov7_qat` toolset utilizes the `pytorch-quantization` library to insert Quantize and De-Quantize (QDQ) nodes into the YOLO architecture, ensuring optimal fusion during TensorRT engine generation `[tools/yolo_deepstream/yolov7_qat/README.md:1-49]`. For YOLOv8/v9/v11 models, calibration cache injection is also supported via `insert_qdq_from_calib_cache.py` `[tools/yolo_deepstream/deepstream_yolo/README.md:68-95]`.

### QAT & QDQ Workflow
The workflow involves several key stages:
1. **Quantization Mapping:** Automatic analysis of the model to insert QDQ nodes based on rules defined in `quantization/rules.py` `[tools/yolo_deepstream/yolov7_qat/README.md:48-48]`.
2. **Calibration Cache Parsing:** The script `tools/yolo_deepstream/deepstream_yolo/insert_qdq_from_calib_cache.py` reads TensorRT calibration cache files (`parse_cache`), extracts hex-encoded scales via `struct.unpack`, and identifies weighted activation edges (`should_quantize_activation_edge`) to insert `QuantizeLinear` and `DequantizeLinear` nodes `[tools/yolo_deepstream/deepstream_yolo/insert_qdq_from_calib_cache.py:45-99]`.
3. **Export & Evaluation:** Converting the fake-quantized model to an explicit-precision ONNX format and executing `eval-trt.sh` to generate the TensorRT engine and run COCO mAP evaluation `[tools/yolo_deepstream/yolov7_qat/README.md:57-65]`, `[tools/yolo_deepstream/yolov7_qat/scripts/eval-trt.sh:18-33]`.

### Data Flow: From PyTorch/ONNX to TensorRT Engine
The following diagram bridges natural language concepts to specific code entities (`qat.py`, `insert_qdq_from_calib_cache.py`, `eval-trt.sh`, `validate_coco.cpp`) for the QAT and QDQ pipelines.

**YOLO QAT and QDQ Code Entity Transformation Flow**
```mermaid
graph TD
    subgraph "PyTorchSpace"
        A["yolov7.pt"] --> B["qat.py quantize"]
        B --> C["FakeQuantModel"]
        C --> D["qat.py export"]
        E["yolov8s_640_dynamic.onnx"] --> F["insert_qdq_from_calib_cache.py"]
        G["CalibrationCache .cache"] --> F
        F --> H["yolov8s_640_dynamic_qdq.onnx"]
    end

    subgraph "TensorRTSpace"
        D --> I["ExplicitPrecisionONNX qat.onnx"]
        H --> J["trtexec --stronglyTyped"]
        I --> K["eval-trt.sh / trtexec"]
        K --> L["EngineArtifact qat.engine"]
        J --> M["EngineArtifact yolov8s_qdq.engine"]
    end

    subgraph "ValidationSpace"
        L --> N["validate_coco.cpp / eval-trt.py"]
        N --> O["COCOMetricsValidation"]
    end
```
Sources: `[tools/yolo_deepstream/yolov7_qat/README.md:16-72]`, `[tools/yolo_deepstream/yolov7_qat/scripts/eval-trt.sh:18-33]`, `[tools/yolo_deepstream/deepstream_yolo/insert_qdq_from_calib_cache.py:45-169]`

## Standalone Validation (`tensorrt_yolo` & `validate_coco.cpp`)

The `tensorrt_yolo` tool provides a high-performance C++ implementation for validating YOLO engines independently of the full DeepStream pipeline.

### COCO Validation Tool
The `validate_coco.cpp` application performs the following core tasks:
- **Argument Parsing:** Uses `argsParser` to extract engine paths, COCO dataset locations, and YOLO versions (`parse_model_path`, `parse_coco_path`, `parse_yolov_version`) `[tools/yolo_deepstream/tensorrt_yolo/samples/validate_coco.cpp:31-49]`.
- **Class Mapping:** Converts 80-index COCO classes to the 91-index paper standard using `coco80_to_coco91_class` `[tools/yolo_deepstream/tensorrt_yolo/samples/validate_coco.cpp:61-72]`.
- **Preprocessing & Inference:** Loads image paths from `val2017.txt` (`readCocoPaths`), runs `yolo.preProcess` or `yolo.preProcess4Validate`, executes `yolo.infer()`, and processes bounding boxes via `yolo.PostProcess` and `xyxy2xywh` for JSON serialization `[tools/yolo_deepstream/tensorrt_yolo/samples/validate_coco.cpp:73-176]`.

Sources: `[tools/yolo_deepstream/tensorrt_yolo/samples/validate_coco.cpp:1-182]`

## DeepStream Deployment & DLA Engine Building (`deepstream_yolo`)

The `deepstream_yolo` directory contains configuration templates (`config_infer_primary_yoloV*.txt`) and custom output parsing libraries (`nvdsinfer_custom_impl_Yolo/nvdsparsebbox_Yolo.cpp`) for integrating YOLO models into `deepstream-app` `[tools/yolo_deepstream/deepstream_yolo/README.md:6-14]`.

### DLA Engine Construction
For Jetson platforms supporting DLA, `build_DLA_engine.sh` automates engine generation:
- **Command:** Uses `trtexec` with `--useDLACore=0`, `--allowGPUFallback`, and `--precisionConstraints=obey` `[tools/yolo_deepstream/deepstream_yolo/build_DLA_engine.sh:18-18]`.
- **Layer Precisions:** Explicitly constrains sensitive layers (e.g., `Split_36`, `Softmax_39`, `Sigmoid_68`) to `fp16` to prevent accuracy loss on DLA INT8 hardware `[tools/yolo_deepstream/deepstream_yolo/build_DLA_engine.sh:18-18]`.

### ONNX Graph Modification
For YOLOv8 and YOLOv9 models, output tensor transposition is required before DeepStream inference. The script `append_transpose_yolov8_v9.py` utilizes `onnx_graphsurgeon` to append a transpose node (`Transpose`, `perm=[0,2,1]`) to the ONNX graph `[tools/yolo_deepstream/deepstream_yolo/append_transpose_yolov8_v9.py:15-27]`.

### DLA Engine Build & Inference Configuration Flow
The following diagram connects deployment configuration files and scripts (`build_DLA_engine.sh`, `config_infer_primary_yoloV8.txt`, `append_transpose_yolov8_v9.py`, `nvdsparsebbox_Yolo.cpp`) to their runtime roles.

**DeepStream YOLO Deployment and DLA Pipeline**
```mermaid
graph LR
    subgraph "ModelPrepSpace"
        A["yolov8s_DAT_640_noqdq.onnx"] --> C["build_DLA_engine.sh"]
        B["yolov8s_DAT_precision_config_calib.cache"] --> C
        D["yolov9-t-converted.onnx"] --> E["append_transpose_yolov8_v9.py"]
    end

    subgraph "TensorRTCompilationSpace"
        C --> F["trtexec --useDLACore=0 --layerPrecisions"]
        F --> G["yolov8s_DAT_640_noqdq_DLA.engine"]
        E --> H["yolov9-t-converted-trans-dynamic_batch_640.onnx"]
    end

    subgraph "DeepStreamRuntimeSpace"
        G --> I["config_infer_primary_yoloV8.txt"]
        I --> J["nvdsparsebbox_Yolo.cpp"]
        J --> K["deepstream-app"]
    end
```
Sources: `[tools/yolo_deepstream/deepstream_yolo/build_DLA_engine.sh:1-19]`, `[tools/yolo_deepstream/deepstream_yolo/append_transpose_yolov8_v9.py:1-28]`, `[tools/yolo_deepstream/deepstream_yolo/config_infer_primary_yoloV8.txt:55-94]`, `[tools/yolo_deepstream/deepstream_yolo/README.md:1-15]`

---

# Page: SAM2 ONNX/TensorRT Export

# SAM2 ONNX/TensorRT Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepstream_dockers/README.md](deepstream_dockers/README.md)
- [src/apps/reference_apps/deepstream-masktracker/README.md](src/apps/reference_apps/deepstream-masktracker/README.md)
- [src/apps/reference_apps/deepstream-tracker-3d/README.md](src/apps/reference_apps/deepstream-tracker-3d/README.md)
- [src/apps/sample_apps/TritonBackendEnsemble/README](src/apps/sample_apps/TritonBackendEnsemble/README)
- [src/apps/sample_apps/TritonOnnxYolo/README](src/apps/sample_apps/TritonOnnxYolo/README)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README)
- [src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion](src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/README.v2xfusion)
- [src/apps/sample_apps/deepstream-lidar-inference-app/README](src/apps/sample_apps/deepstream-lidar-inference-app/README)
- [tools/sam2-onnx-tensorrt/run.sh](tools/sam2-onnx-tensorrt/run.sh)

</details>



The `tools/sam2-onnx-tensorrt` utility is designed to export the Meta Segment Anything Model 2 (SAM2) modules into ONNX format for TensorRT acceleration within the DeepStream SDK's **MaskTracker** reference application [src/apps/reference_apps/deepstream-masktracker/README.md:18-31](). Because SAM2 relies on a complex architecture with temporal memory banks, the export workflow partitions the model into distinct functional ONNX modules [src/apps/reference_apps/deepstream-masktracker/README.md:21-31]().

---

## 1. SAM2 Module Decomposition

The SAM2 architecture is decomposed into four individual ONNX modules to support multi-object video segmentation and memory-based tracking:

| Module Name | ONNX Filename | Role in MaskTracker |
| :--- | :--- | :--- |
| **Image Encoder** | `image_encoder.onnx` | Extracts visual feature embeddings from video frames [src/apps/reference_apps/deepstream-masktracker/README.md:21]() |
| **Mask Decoder** | `mask_decoder.onnx` | Generates segmentation masks from prompts and image features [src/apps/reference_apps/deepstream-masktracker/README.md:21]() |
| **Memory Attention** | `memory_attention.onnx` | Aggregates temporal context from historical frames stored in memory [src/apps/reference_apps/deepstream-masktracker/README.md:21]() |
| **Memory Encoder** | `memory_encoder.onnx` | Encodes current frame masks and features into the memory bank [src/apps/reference_apps/deepstream-masktracker/README.md:21]() |

Sources:
- [src/apps/reference_apps/deepstream-masktracker/README.md:18-31]()

---

## 2. Export Workflow

The export process is automated via `tools/sam2-onnx-tensorrt/run.sh`, which installs package dependencies, retrieves pre-trained checkpoints, and invokes the Python export script [tools/sam2-onnx-tensorrt/run.sh:16-28](). The script allows selecting model configurations such as `tiny`, `small`, `base_plus`, or `large` [tools/sam2-onnx-tensorrt/run.sh:19-22]().

### Bridge: Natural Language to Code Entity Space (Export Execution)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ModelCheckpointDownload"] --> B["PythonEnvironmentSetup"]
        B --> C["SAM2ONNXConversion"]
    end

    subgraph "CodeEntitySpace"
        D["download_ckpts.sh"] --> E["run.sh"]
        E --> F["export_sam2_onnx.py"]
        F --> G["image_encoder.onnx"]
        F --> H["mask_decoder.onnx"]
        F --> I["memory_attention.onnx"]
        F --> J["memory_encoder.onnx"]
    end

    A --> D
    C --> F

    style D stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```

Sources:
- [tools/sam2-onnx-tensorrt/run.sh:16-28]()

---

## 3. Integration with MaskTracker

Once exported, the ONNX models are copied into the DeepStream model repository path so that TensorRT can build optimized engine files upon application startup [tools/sam2-onnx-tensorrt/run.sh:25-28](). These engines are loaded by the `nvmultiobjecttracker` plugin during execution of `deepstream-app` [src/apps/reference_apps/deepstream-masktracker/README.md:86-95]().

### Bridge: Natural Language to Code Entity Space (Deployment Mapping)

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["ModelDeployment"] --> B["DeepStreamPipelineExecution"]
    end

    subgraph "CodeEntitySpace"
        C["/opt/nvidia/deepstream/deepstream/samples/models/Tracker/"] --> D["deepstream-app"]
        D --> E["nvmultiobjecttracker"]
        E --> F["TensorRT Engine Builder"]
    end

    A --> C
    B --> D

    style C stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```

Sources:
- [tools/sam2-onnx-tensorrt/run.sh:25-28]()
- [src/apps/reference_apps/deepstream-masktracker/README.md:86-95]()

---

## 4. Logging and Execution

During the execution of `tools/sam2-onnx-tensorrt/run.sh`, logs and status outputs are printed directly to standard output [tools/sam2-onnx-tensorrt/run.sh:1-28](). If TensorRT fails to compile the exported ONNX files due to version mismatches or unsupported operators, verify the environment prerequisites and GPU compute capabilities specified in the MaskTracker setup documentation [src/apps/reference_apps/deepstream-masktracker/README.md:23-25]().

Sources:
- [tools/sam2-onnx-tensorrt/run.sh:1-28]()
- [src/apps/reference_apps/deepstream-masktracker/README.md:20-35]()

---

# Page: Inference Builder

# Inference Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepstream_libraries/build/build_package.sh](deepstream_libraries/build/build_package.sh)
- [skills/amc-run-sample-calibration/skill-card.md](skills/amc-run-sample-calibration/skill-card.md)
- [skills/inference-builder/skill-card.md](skills/inference-builder/skill-card.md)
- [src/apps/sample_apps/deepstream-test5/configs/test5_config_file_src_infer_tiler_demux.txt](src/apps/sample_apps/deepstream-test5/configs/test5_config_file_src_infer_tiler_demux.txt)
- [tools/auto-magic-calib/compose/ms/compose.yml](tools/auto-magic-calib/compose/ms/compose.yml)
- [tools/auto-magic-calib/compose/ui/compose.yml](tools/auto-magic-calib/compose/ui/compose.yml)
- [tools/deepstream-otelcol/start-collector.sh](tools/deepstream-otelcol/start-collector.sh)
- [tools/inference_builder/builder/samples/README.md](tools/inference_builder/builder/samples/README.md)
- [tools/inference_builder/builder/samples/changenet/Dockerfile](tools/inference_builder/builder/samples/changenet/Dockerfile)
- [tools/inference_builder/builder/samples/cradio/Dockerfile](tools/inference_builder/builder/samples/cradio/Dockerfile)
- [tools/inference_builder/builder/samples/cradio/prepare_engine.sh](tools/inference_builder/builder/samples/cradio/prepare_engine.sh)
- [tools/inference_builder/builder/samples/ds_app/Dockerfile](tools/inference_builder/builder/samples/ds_app/Dockerfile)
- [tools/inference_builder/builder/samples/ds_app/Dockerfile.dgxspark](tools/inference_builder/builder/samples/ds_app/Dockerfile.dgxspark)
- [tools/inference_builder/builder/samples/ds_app/Dockerfile.tegra](tools/inference_builder/builder/samples/ds_app/Dockerfile.tegra)
- [tools/inference_builder/builder/samples/ds_app/classification/README.md](tools/inference_builder/builder/samples/ds_app/classification/README.md)
- [tools/inference_builder/builder/samples/ds_app/detection/README.md](tools/inference_builder/builder/samples/ds_app/detection/README.md)
- [tools/inference_builder/builder/samples/ds_app/gdino/README.md](tools/inference_builder/builder/samples/ds_app/gdino/README.md)
- [tools/inference_builder/builder/samples/ds_app/segmentation/README.md](tools/inference_builder/builder/samples/ds_app/segmentation/README.md)
- [tools/inference_builder/builder/samples/dummy/Dockerfile](tools/inference_builder/builder/samples/dummy/Dockerfile)
- [tools/inference_builder/builder/tests/README.md](tools/inference_builder/builder/tests/README.md)
- [tools/inference_builder/builder/tests/test_docker_builds.py](tools/inference_builder/builder/tests/test_docker_builds.py)
- [tools/inference_builder/doc/usage.md](tools/inference_builder/doc/usage.md)
- [tools/inference_builder/mcp/QUICK_NORMALIZATION_REFERENCE.md](tools/inference_builder/mcp/QUICK_NORMALIZATION_REFERENCE.md)
- [tools/inference_builder/schemas/RESPONDERS.md](tools/inference_builder/schemas/RESPONDERS.md)

</details>



## Purpose and Scope

`tools/inference_builder` is a declarative tooling framework within NVIDIA DeepStream that automates the generation of GPU-accelerated vision and streaming inference applications. It processes YAML-based declarations, validates them against strict JSON schemas, renders code using Jinja2 templates, integrates OpenAPI-driven REST/gRPC server endpoints (responders), and packages applications into production-ready Docker containers with automated test suites.

---

## 1. Declarative Architecture & Schema Validation

The Inference Builder uses a structured YAML configuration file (`app.yaml`) to describe inference pipelines without manually writing low-level GStreamer or TensorRT boilerplates. The configuration defines the pipeline name, model repository paths, model definitions, input/output tensors, routing rules, and server settings [tools/inference_builder/doc/usage.md:33-49]().

```yaml
name: "detector"
model_repo: "/workspace/models"
models:
- name: rtdetr
  backend: deepstream/nvinfer
  max_batch_size: 4
  input:
  - name: media_url
    data_type: TYPE_CUSTOM_DS_MEDIA_URL
    dims: [ -1 ]
  parameters:
    infer_config_path:
      - nvdsinfer_config.yaml
```
*Sources: [tools/inference_builder/doc/usage.md:33-49]*, [tools/inference_builder/doc/usage.md:54-75]*

### Normalization and Preprocessing Constraints
When generating DeepStream `nvinfer` configurations, pre-processing parameters like `net-scale-factor` and channel-wise `offsets` must align with the model's training pipeline [tools/inference_builder/mcp/QUICK_NORMALIZATION_REFERENCE.md:3-6]().

| Parameter | Purpose | Typical Values |
| :--- | :--- | :--- |
| `net-scale-factor` | Scales pixel values (e.g., from `[0-255]`) | `0.00392156862745098` (`1/255`), `0.5`, `1.0` [tools/inference_builder/mcp/QUICK_NORMALIZATION_REFERENCE.md:8-14]() |
| `offsets` | Per-channel mean subtraction (`R;G;B`) | `0;0;0`, `127.5;127.5;127.5`, `123.675;116.28;103.53` (ImageNet) [tools/inference_builder/mcp/QUICK_NORMALIZATION_REFERENCE.md:15-24]() |

### System-to-Code Mapping Diagram

```mermaid
graph TD
    UserConfig["User YAML Configuration (app.yaml)"] --> SchemaValidator["Schema Validator (schemas/config.schema.json)"]
    SchemaValidator --> MainBuilder["Builder Engine (builder/main.py)"]
    MainBuilder --> JinjaEngine["Jinja2 Template Renderer"]
    JinjaEngine --> GenCode["Generated Application Package (builder/samples/ds_app)"]
    GenCode --> DockerBuild["Docker Image Build (Dockerfile.tegra / Dockerfile.dgxspark)"]
```
*Sources: [tools/inference_builder/doc/usage.md:33-37](), [tools/inference_builder/builder/samples/ds_app/classification/README.md:60-93]()*

Sources: [tools/inference_builder/doc/usage.md:33-88](), [tools/inference_builder/mcp/QUICK_NORMALIZATION_REFERENCE.md:3-24](), [tools/inference_builder/builder/samples/ds_app/classification/README.md:60-93]()

---

## 2. Jinja Templates & Code Generation

The core generation utility is executed via `builder/main.py`, which parses the CLI arguments, resolves schemas, and invokes template renderers [tools/inference_builder/doc/usage.md:8-32]().

### Command Line Interface
```bash
python builder/main.py --server-type [triton|fastapi|serverless] -o [OUTPUT_DIR] -a [API_SPEC] config
```
*Sources: [tools/inference_builder/doc/usage.md:8-10]*, [tools/inference_builder/doc/usage.md:16-21]*

### Key Options and Arguments
- `--server-type`: Selects the serving backend (`triton`, `fastapi`, or `serverless`) [tools/inference_builder/doc/usage.md:16-17]().
- `-o`, `--output-dir`: Specifies the target directory for generated code artifacts [tools/inference_builder/doc/usage.md:18-19]().
- `-a`, `--api-spec`: Path to the OpenAPI specification file [tools/inference_builder/doc/usage.md:20-21]().
- `-c`, `--custom-module`: Injects custom Python modules into the processing pipeline [tools/inference_builder/doc/usage.md:22-23]().
- `-t`, `--tar-output`: Compresses the generated output bundle into a single archive [tools/inference_builder/doc/usage.md:24-25]().

Sources: [tools/inference_builder/doc/usage.md:8-32]()

---

## 3. API Responders & Endpoints

Server implementations leverage responders to map incoming API endpoints to internal pipeline operations [tools/inference_builder/schemas/RESPONDERS.md:3-8](). Responders are declared under the `server.responders` block [tools/inference_builder/schemas/RESPONDERS.md:3]() and correspond to Jinja2 templates located in `templates/responder/` [tools/inference_builder/schemas/RESPONDERS.md:7]().

### Available Responders

| Key | Template File | Operation Name | Description |
| :--- | :--- | :--- | :--- |
| `infer` | `infer.jinja.py` | `inference` or chat completion | Main model prediction / inference endpoint [tools/inference_builder/schemas/RESPONDERS.md:15]() |
| `add_file` | `add_file.jinja.py` | `add_media_file` | Uploads and registers media assets [tools/inference_builder/schemas/RESPONDERS.md:16]() |
| `del_file` | `del_file.jinja.py` | `delete_media_file` | Deletes a registered asset [tools/inference_builder/schemas/RESPONDERS.md:17]() |
| `list_files` | `list_files.jinja.py` | `list_media_files` | Lists registered assets [tools/inference_builder/schemas/RESPONDERS.md:18]() |
| `add_live_stream` | `add_live_stream.jinja.py` | `add_live_stream` | Registers a live video stream [tools/inference_builder/schemas/RESPONDERS.md:19]() |
| `del_live_stream` | `del_live_stream.jinja.py` | `delete_live_stream` | Removes a live stream source [tools/inference_builder/schemas/RESPONDERS.md:20]() |
| `list_live_streams` | `list_live_streams.jinja.py` | `list_live_streams` | Lists active live streams [tools/inference_builder/schemas/RESPONDERS.md:21]() |
| `healthy_ready` | `healthy_ready.jinja.py` | `health_ready_v1_health_ready_get` | System health and readiness probe [tools/inference_builder/schemas/RESPONDERS.md:22]() |

### Responder Configuration Schema
Each responder entry defines transformation templates for request and response payloads using Jinja2 syntax [tools/inference_builder/schemas/RESPONDERS.md:126-152]():

```yaml
server:
  responders:
    infer:
      operation: inference
      requests:
        InferenceRequest: >
          {
            "images": {{ request.input|tojson }}
          }
      responses:
        InferenceResponse: >
          {
            "data": {{ response.output|tojson }},
            "model": "my-model"
          }
```
*Sources: [tools/inference_builder/schemas/RESPONDERS.md:44-60]*, [tools/inference_builder/schemas/RESPONDERS.md:126-171]*

Sources: [tools/inference_builder/schemas/RESPONDERS.md:1-228]()

---

## 4. MCP Server & AI Agent Integration

Inference Builder integrates with agentic workflows (such as Claude Code and Codex) via the `skills/inference-builder` skill definition [skills/inference-builder/skill-card.md:41-43]().

### Agent Skill Execution Flow
- **Task Scope**: Generates deployable Vision AI pipelines with high-performance video and streaming capabilities on NVIDIA GPUs [skills/inference-builder/skill-card.md:1-3]().
- **Safety Enforcement**: Enforces least-privilege credential usage, input validation, and sanitizes code generation to prevent command or path injection [skills/inference-builder/skill-card.md:21]().
- **Evaluations**: Validates correctness, security, discoverability, and efficiency against isolation benchmark suites [skills/inference-builder/skill-card.md:48-56]().

Sources: [skills/inference-builder/skill-card.md:1-85]()

---

## 5. Docker Sample Builds, Testing, and Security

The framework includes reference implementations and a robust testing suite for validating builds across x86, Tegra, and DGX Spark architectures [tools/inference_builder/builder/tests/README.md:3-14](), [tools/inference_builder/builder/samples/ds_app/classification/README.md:60-93]().

### Sample Application Catalog
- **Classification**: `pcbclassification` and `changenet-classify` using TAO visual change detection models [tools/inference_builder/builder/samples/ds_app/classification/README.md:3-5]().
- **Detection**: `rtdetr`, `mask2former`, `resnet`, and `peoplenet_transformer` [tools/inference_builder/builder/samples/ds_app/detection/README.md:4-7]().
- **Segmentation**: `citysemsegformer` [tools/inference_builder/builder/samples/ds_app/segmentation/README.md:4]() semantic segmentation.
- **Grounding DINO**: `gdino` and `mask_gdino` text-prompt object detection [tools/inference_builder/builder/samples/ds_app/gdino/README.md:3-5]().

### Container Test Suite Execution
The test harness (`test_docker_builds.py` and `run_tests.sh`) validates container parameters, log outputs, and error patterns [tools/inference_builder/builder/tests/README.md:16-20]():

```bash
chmod +x run_tests.sh
./run_tests.sh standard -t "frame_sampling"
```
*Sources: [tools/inference_builder/builder/tests/README.md:35-47]*

### Security Implementation in Test Runner
`tools/inference_builder/builder/tests/test_docker_builds.py` incorporates strict security checks:
- **`validate_app_name`**: Restricts application names to alphanumeric characters, underscores, and hyphens [tools/inference_builder/builder/tests/test_docker_builds.py:53-56]().
- **`validate_script_command`**: Inspects shell scripts and arguments to block metacharacters (`;&|``), command substitution (`$()`), and redirection [tools/inference_builder/builder/tests/test_docker_builds.py:59-121]().
- **`validate_safe_path`**: Prevents directory traversal attacks and unauthorized access to system paths like `/etc`, `/sys`, and `/proc` [tools/inference_builder/builder/tests/test_docker_builds.py:151-172]().

### Code Entity Dataflow Diagram

```mermaid
graph TD
    TestScript["Test Entry Point (test_docker_builds.py)"] --> ValidateApp["validate_app_name()"]
    TestScript --> ValidateCmd["validate_script_command()"]
    TestScript --> ValidatePath["validate_safe_path()"]
    ValidateApp --> SubprocessExec["Subprocess Execution (subprocess.run)"]
    ValidateCmd --> SubprocessExec
    ValidatePath --> SubprocessExec
    SubprocessExec --> ContainerLog["Log Capture & Error Pattern Scanner"]
    ContainerLog --> TestResult["Test Pass / Fail Assertion"]
```
*Sources: [tools/inference_builder/builder/tests/test_docker_builds.py:30-172]()*

Sources: [tools/inference_builder/builder/tests/README.md:1-130](), [tools/inference_builder/builder/tests/test_docker_builds.py:30-210](), [tools/inference_builder/builder/samples/ds_app/classification/README.md:60-93]()

---

# Page: AutoMagicCalib Camera Calibration

# AutoMagicCalib Camera Calibration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/amc-run-rtsp-calibration/BENCHMARK.md](skills/amc-run-rtsp-calibration/BENCHMARK.md)
- [skills/amc-run-rtsp-calibration/skill-card.md](skills/amc-run-rtsp-calibration/skill-card.md)
- [skills/amc-run-sample-calibration/BENCHMARK.md](skills/amc-run-sample-calibration/BENCHMARK.md)
- [skills/amc-run-sample-calibration/SKILL.md](skills/amc-run-sample-calibration/SKILL.md)
- [skills/amc-run-video-calibration/BENCHMARK.md](skills/amc-run-video-calibration/BENCHMARK.md)
- [skills/amc-run-video-calibration/skill-card.md](skills/amc-run-video-calibration/skill-card.md)
- [skills/amc-setup-calibration-stack/BENCHMARK.md](skills/amc-setup-calibration-stack/BENCHMARK.md)
- [skills/amc-setup-calibration-stack/skill-card.md](skills/amc-setup-calibration-stack/skill-card.md)
- [tools/auto-magic-calib/README.md](tools/auto-magic-calib/README.md)
- [tools/auto-magic-calib/compose/ms/compose.yml](tools/auto-magic-calib/compose/ms/compose.yml)
- [tools/auto-magic-calib/compose/ui/compose.yml](tools/auto-magic-calib/compose/ui/compose.yml)
- [tools/deepstream-otelcol/start-collector.sh](tools/deepstream-otelcol/start-collector.sh)
- [tools/inference_builder/builder/samples/README.md](tools/inference_builder/builder/samples/README.md)
- [tools/inference_builder/builder/samples/changenet/Dockerfile](tools/inference_builder/builder/samples/changenet/Dockerfile)
- [tools/inference_builder/builder/samples/cradio/Dockerfile](tools/inference_builder/builder/samples/cradio/Dockerfile)
- [tools/inference_builder/builder/samples/cradio/prepare_engine.sh](tools/inference_builder/builder/samples/cradio/prepare_engine.sh)
- [tools/inference_builder/builder/samples/ds_app/Dockerfile](tools/inference_builder/builder/samples/ds_app/Dockerfile)
- [tools/inference_builder/builder/samples/ds_app/Dockerfile.dgxspark](tools/inference_builder/builder/samples/ds_app/Dockerfile.dgxspark)
- [tools/inference_builder/builder/samples/ds_app/Dockerfile.tegra](tools/inference_builder/builder/samples/ds_app/Dockerfile.tegra)
- [tools/inference_builder/builder/samples/dummy/Dockerfile](tools/inference_builder/builder/samples/dummy/Dockerfile)

</details>



AutoMagicCalib (`AMC`) is an automated multi-camera intrinsic and extrinsic calibration microservice and tool suite within NVIDIA DeepStream (`tools/auto-magic-calib/README.md:1-5`). It eliminates traditional physical calibration patterns (such as checkerboards) by leveraging DeepStream object detection and tracking on moving objects (e.g., people or vehicles) in regular operational footage (`tools/auto-magic-calib/README.md:3-6`). It provides camera projection matrices and lens distortion parameters necessary for 3D reconstruction, spatial analytics, and Multi-View 3D Tracking (`MV3DT`) pipelines (`tools/auto-magic-calib/README.md:3-5`).

---

## 1. System Architecture & Docker Deployment

The AutoMagicCalib ecosystem is structured as a client-server microservice deployment managed via Docker Compose (`tools/auto-magic-calib/compose/ms/compose.yml:1-51`, `tools/auto-magic-calib/compose/ui/compose.yml:1-13`). It separates the calibration microservice back-end (`auto-magic-calib-ms`) from the interactive Web UI (`auto-magic-calib-ui`).

### Microservice & UI Containers

| Component | Container Name | Image Reference | Default Port | Key Environment Variables / Mounts |
| :--- | :--- | :--- | :--- | :--- |
| **Microservice** | `auto-magic-calib-ms-1` | `nvcr.io/nvidia/vss-core/vss-auto-calibration:3.3.0` | `8000` | `VGGT_MODEL_PATH`, `ipc: host`, Runtime: `nvidia`, Volumes: `projects/`, `models/vggt` `[tools/auto-magic-calib/compose/ms/compose.yml:2-30]()` |
| **Web UI** | `auto-magic-calib-ui-1` | `nvcr.io/nvidia/vss-core/vss-auto-calibration-ui:3.3.0` | `5000` | `API_URL` pointing to microservice endpoint `[tools/auto-magic-calib/compose/ui/compose.yml:2-10]()` |

```mermaid
graph TD
    subgraph "Docker Compose Config"
        MSCompose["compose/ms/compose.yml"]
        UICompose["compose/ui/compose.yml"]
    end

    subgraph "Microservice Container [auto-magic-calib-ms-1]"
        Uvicorn["uvicorn main:app --port 8000"]
        Entrypoint["docker/entrypoint.sh"]
        VGGTModel["/tmp/vggt_model/vggt_1B_commercial.pt"]
        ProjectsDir["server/projects"]
    end

    subgraph "Web UI Container [auto-magic-calib-ui-1]"
        UIApp["vss-auto-calibration-ui:3.3.0"]
    end

    MSCompose -- "Defines service" --> Uvicorn
    UICompose -- "Defines service" --> UIApp
    Entrypoint -- "Initializes & executes" --> Uvicorn
    Uvicorn -- "Loads weights" --> VGGTModel
    Uvicorn -- "Reads/Writes" --> ProjectsDir
    UIApp -- "HTTP REST API /v1" --> Uvicorn

    style MSCompose fill:#none,stroke:#333,stroke-width:2px
    style UICompose fill:#none,stroke:#333,stroke-width:2px
    style Uvicorn fill:#none,stroke:#333,stroke-width:2px
    style Entrypoint fill:#none,stroke:#333,stroke-width:2px
    style VGGTModel fill:#none,stroke:#333,stroke-width:2px
    style ProjectsDir fill:#none,stroke:#333,stroke-width:2px
    style UIApp fill:#none,stroke:#333,stroke-width:2px
```

Sources: `[tools/auto-magic-calib/compose/ms/compose.yml:1-50]()`, `[tools/auto-magic-calib/compose/ui/compose.yml:1-12]()`

---

##  2. The 7-Step Web UI Workflow & REST API

AutoMagicCalib exposes a guided 7-step Web UI workflow and equivalent REST API endpoints (`/v1`) to process video streams or datasets (`tools/auto-magic-calib/README.md:25`, `tools/auto-magic-calib/compose/ms/compose.yml:46`).

```mermaid
sequenceDiagram
    autonumber
    participant UI as "Web UI / Client"
    participant FastAPI as "FastAPI main:app"
    participant CalibEngine as "Calibration Engine"
    participant VGGTProc as "VGGT Module"
    participant ExportMod as "MV3DT Export"

    UI->>FastAPI: POST /v1/projects (Project Setup)
    UI->>FastAPI: POST /v1/projects/{id}/videos (Video Configuration)
    UI->>FastAPI: POST /v1/projects/{id}/parameters (Parameters)
    UI->>FastAPI: POST /v1/projects/{id}/rectification (Rectification)
    UI->>FastAPI: POST /v1/projects/{id}/alignment (Manual Alignment)
    UI->>FastAPI: POST /v1/projects/{id}/calibrate (Execute AMC / VGGT)
    FastAPI->>CalibEngine: run_calibration()
    CalibEngine->>VGGTProc: refine_with_vggt()
    VGGTProc-->>CalibEngine: updated matrices
    CalibEngine-->>FastAPI: convergence & YAML outputs
    FastAPI-->>UI: GET /v1/projects/{id}/results (Results & Verification)
    UI->>ExportMod: export_to_mv3dt()
```

Sources: `[tools/auto-magic-calib/README.md:25-41]`, `[tools/auto-magic-calib/compose/ms/compose.yml:39-46]`

1. **Project Setup**: Initialize project context and directories under `${PROJECT_DIR}` (`tools/auto-magic-calib/README.md:35`, `tools/auto-magic-calib/compose/ms/compose.yml:29`).
2. **Video Configuration**: Register input streams (`cam_*.mp4` or live RTSP endpoints) (`tools/auto-magic-calib/README.md:36`).
3. **Parameters**: Define detector weights, tracking profiles, and optional ground truth focal length overrides (`tools/auto-magic-calib/README.md:12,37`).
4. **Rectification**: Choose Auto, Manual, or pre-rectified workflows with live frame previews and full-video generation (`tools/auto-magic-calib/README.md:14,38`).
5. **Manual Alignment**: Define world coordinate anchors and scale markers (`tools/auto-magic-calib/README.md:39`).
6. **Execute Calibration**: Run trajectory-based geometric calibration (`AMC`) or deep-learning model-based regression (`VGGT`), followed by bundle adjustment (`tools/auto-magic-calib/README.md:7,23,40`, `tools/auto-magic-calib/compose/ms/compose.yml:22`).
7. **Results**: Visualize score metric graphs, lens parameters, trajectory overlays, virtual-GT evaluations, and draw spatial ROIs/tripwires for downstream applications (`tools/auto-magic-calib/README.md:17-21,41`).

---

## 3. Calibration Methodologies: AMC vs. VGGT

AutoMagicCalib supports two complementary pipelines for parameter estimation (`tools/auto-magic-calib/README.md:7`):

* **Geometry-Based Approach (AMC)**:
  - Uses DeepStream object detection and tracking to extract moving tracklets across multiple camera frames (`tools/auto-magic-calib/README.md:5`).
  - Analyzes epipolar geometry and crossing trajectories to estimate focal lengths, camera rotations, and translations without physical calibration boards (`tools/auto-magic-calib/README.md:3-5`).
* **Model-Based Approach (VGGT)**:
  - Leverages learned regression models (`vggt_1B_commercial.pt`) for robust parameter estimation, capable of operating independently or refining AMC outputs (`tools/auto-magic-calib/README.md:7,15`, `tools/auto-magic-calib/compose/ms/compose.yml:22`).
  - Mounted via read-only volumes inside the microservice container (`tools/auto-magic-calib/compose/ms/compose.yml:30`).

### Calibration Outputs

Results are serialized into structured configuration files consumed by DeepStream 3D sensing components:
* `distortion.yaml`: Radial and tangential lens distortion coefficients ($k_1$, etc.) (`tools/auto-magic-calib/README.md:10,44`).
* Camera Projection Matrices ($3 \times 4$ intrinsic/extrinsic matrices combining focal length, optical center, rotation $R$, and translation $T$) (`tools/auto-magic-calib/README.md:3,11`).

Sources: `[tools/auto-magic-calib/README.md:3-23]`, `[tools/auto-magic-calib/compose/ms/compose.yml:22-30]`

---

## 4. Shared Layout Post-Processing & MV3DT Export

Once calibration parameters are computed, AutoMagicCalib executes shared post-processing workflows (`tools/auto-magic-calib/README.md:16`):
* **Trajectory Overlays**: Visualizes bounding box tracks projected onto the estimated ground plane (`tools/auto-magic-calib/README.md:17-20`).
* **Ground Truth Evaluation**: Computes $L_2$ position errors and reprojection error metrics when ground truth files (`ground_truth.json`, `calibration.json`) are provided (`tools/auto-magic-calib/README.md:24,50-52`).
* **MV3DT Export**: Formats camera parameters for direct integration with `deepstream-tracker-3d-multi-view` (Multi-View 3D Tracking) pipelines, enabling unified bird's-eye view (BEV) rendering and cross-camera tracking via MQTT (`tools/auto-magic-calib/README.md:16`).

Sources: `[tools/auto-magic-calib/README.md:16-24]`

---

## 5. Developer Automation via Agent Skills

AutoMagicCalib integrates with AI coding assistant skills located in `skills/` to streamline deployments, sample validation, and custom dataset tuning (`skills/amc-run-sample-calibration/SKILL.md:1-13`):

* `amc-setup-calibration-stack`: Provisions Docker Compose services and NGC API authentication (`tools/auto-magic-calib/README.md:98-126`, `skills/amc-setup-calibration-stack/skill-card.md:1-3`).
* `amc-run-sample-calibration`: Validates installation against the bundled synthetic warehouse sample dataset (`sdg_08_2_sample_data_010926.zip`) (`skills/amc-run-sample-calibration/SKILL.md:35-44`).
* `amc-run-video-calibration`: Orchestrates automated calibration runs against user-supplied local MP4 files (`skills/amc-run-video-calibration/skill-card.md:1-3`).
* `amc-run-rtsp-calibration`: Configures live stream ingestion and recording via VIOS for calibration without pre-recorded video assets (`skills/amc-run-rtsp-calibration/skill-card.md:1-13`).

Sources: `[skills/amc-run-sample-calibration/SKILL.md:1-44]`, `[skills/amc-setup-calibration-stack/skill-card.md:1-3]`, `[skills/amc-run-video-calibration/skill-card.md:1-3]`, `[skills/amc-run-rtsp-calibration/skill-card.md:1-13]`

---

# Page: AI Coding Agent Skills & Example Prompts

# AI Coding Agent Skills & Example Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/README.md](skills/README.md)

</details>



## Purpose & Scope

The DeepStream codebase includes an agentic skills framework under `skills/` and `.claude/skills`, designed to accelerate video analytics application development using AI coding assistants such as Cursor and Claude Code [skills/README.md:6-8](). This framework provides domain-specific knowledge packages, reference documentation, validation guardrails, and executable scripts that guide AI agents to produce idiomatic C, Python (`pyservicemaker`), and configuration artifacts [skills/README.md:91-95](). 

This parent page provides a high-level overview of the twenty-one available agentic skills, installation workflows, and the companion `example_prompts/` catalog [skills/README.md:75-95](). For detailed technical references, see the child pages:
- **[Available Skills Reference](#9.1)** — Detailed breakdowns for `deepstream-dev`, pipeline generators, config auditors, profilers, import tools, and RTVI/AMC microservices.
- **[Example Prompts Catalog](#9.2)** — Pre-built prompt specifications for video inference, multi-stream tracking, VLM pipelines, and parallel inference.
- **[Skill Evaluation & Benchmarks](#9.3)** — Validation datasets (`evals/evals.json`), benchmark reports, and skill-card metadata.

---

## 9.1. Agentic Skills Framework & Installation

An **agentic skill** is a structured knowledge package conforming to the standard `SKILL.md` convention [skills/README.md:91-93](). It encapsulates reference files, preflight check scripts, and automation hooks that allow AI assistants to query deep architectural details without manual file referencing [skills/README.md:89-93]().

### Ecosystem Overview
The framework ships twenty-one distinct skills categorized into core development, inspection, generation, auditing, profiling, model onboarding, and application-specific microservices [skills/README.md:71-75]():

| Skill Category | Key Skills | Primary Function |
| :--- | :--- | :--- |
| **Core Dev & Pipeline** | `deepstream-dev`, `deepstream-generate-pipeline`, `deepstream-generate-config` | Hand-authoring `pyservicemaker` code, retrieving 270+ verified `gst-launch` patterns [skills/README.md:99-101]() |
| **Inspection & Audit** | `deepstream-inspect-stack`, `deepstream-audit-config`, `deepstream-inspect-rtsp` | Diagnosing CUDA/TensorRT/driver compatibility and auditing configuration files |
| **Profiling & Setup** | `deepstream-profile-pipeline`, `deepstream-setup-on-wsl`, `deepstream-build-compute-stack` | Nsight Systems profiling and host provisioning for x86 and Jetson |
| **Model & Vision** | `deepstream-import-vision-model`, `deepstream-eval-and-finetune` | End-to-end model onboarding and AutoML fine-tuning pipelines |
| **Domain Apps & RTVI** | `deepstream-run-mv3dt`, `deepstream-sop`, `rtvi-cv-*`, `rtvi-vlm-*`, `amc-*` | Multi-view 3D tracking, SOP compliance, VSS alerts, and AutoMagicCalib stacks |

Sources: [skills/README.md:54-74](), [skills/README.md:97-101]()

### Natural Language to Code Mapping (Core Framework)
The following diagram illustrates how user intent in natural language is transformed into concrete DeepStream SDK code entities via the agentic skills framework.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'Create a pyservicemaker pipeline'"]
        B["'Audit deepstream-app configuration'"]
        C["'Import YOLOv11 ONNX model'"]
    end

    subgraph "AgenticSkillLayer"
        D["deepstream-dev"]
        E["deepstream-audit-config"]
        F["deepstream-import-vision-model"]
    end

    subgraph "CodeEntitySpace"
        G["pyservicemaker.Pipeline"]
        H["nvds_config_file_parser"]
        I["nvinfer / NvDsInferContext"]
    end

    A --> D --> G
    B --> E --> H
    C --> F --> I
```
Sources: [skills/README.md:54-61](), [skills/README.md:97-101]()

For complete documentation on each skill's usage, inputs, and outputs, see **[Available Skills Reference](#9.1)**.

---

## 9.2. Example Prompts Catalog

The top-level `example_prompts/` directory provides production-ready prompt templates designed to be executed with AI coding assistants alongside the `deepstream-dev` and `import-vision-model` skills [skills/README.md:75-86](). These prompts supply strict architectural constraints, expected input formats, and target performance metrics.

### Featured Prompt Categories
* **Video Inference & Tracking**: Multi-stream RTSP ingestion with `nvstreammux` and `nvmultiobjecttracker` [skills/README.md:75]().
* **Vision-Language Models (VLM) & RTVI**: Real-time video intelligence pipelines bridging visual encoders with multimodal LLMs and Kafka messaging [skills/README.md:73]().
* **Parallel Inference & Analytics**: Branched pipelines utilizing `nvdsmetamux` and `nvdsanalytics` spatial filtering [skills/README.md:58]().

### Natural Language to Artifact Flow
This diagram maps prompt inputs to generated DeepStream configuration and code artifacts.

```mermaid
graph LR
    subgraph "PromptInputs"
        P1["rtvi_vlm_core_app.md"]
        P2["import_vision_model_detection_pipeline.md"]
    end

    subgraph "AgentProcessing"
        Agent["AIAssistant"]
    end

    subgraph "GeneratedArtifacts"
        A1["src/rtvi_app/main.py"]
        A2["models/yolov11/engine.plan"]
        A3["configs/nvinfer_config.txt"]
    end

    P1 --> Agent
    P2 --> Agent
    Agent --> A1
    Agent --> A2
    Agent --> A3
```
Sources: [skills/README.md:75-86]()

For the complete catalog of prompts, parameter configurations, and expected outputs, see **[Example Prompts Catalog](#9.2)**.

---

## 9.3. Skill Evaluation & Benchmarks

To ensure the reliability and correctness of generated code and agent workflows, the framework maintains an evaluation suite located under skill-specific `evals/` directories and BENCHMARK reports [skills/README.md:34]().

* **Evaluation Datasets (`evals.json`)**: Curated test cases assessing code generation accuracy, configuration validity, and model conversion success rates.
* **Skill Metadata (`skill-card.md`)**: Embedded performance cards tracking token efficiency, tool invocation success, and execution preflight criteria.

For details on test harnesses, validation scripts, and benchmark metrics, see **[Skill Evaluation & Benchmarks](#9.3)**.

---

## Related Child Pages

- [Available Skills Reference](#9.1)
- [Example Prompts Catalog](#9.2)
- [Skill Evaluation & Benchmarks](#9.3)

---

# Page: Available Skills Reference

# Available Skills Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepstream_libraries/README.md](deepstream_libraries/README.md)
- [deepstream_libraries/build/README.md](deepstream_libraries/build/README.md)
- [deepstream_libraries/build/pyproject.toml](deepstream_libraries/build/pyproject.toml)
- [skills/deepstream-audit-config/references/design_review.md](skills/deepstream-audit-config/references/design_review.md)
- [skills/deepstream-build-compute-stack/README.md](skills/deepstream-build-compute-stack/README.md)
- [skills/deepstream-dev/SKILL.md](skills/deepstream-dev/SKILL.md)
- [skills/deepstream-dev/evals/evals.json](skills/deepstream-dev/evals/evals.json)
- [skills/deepstream-dev/references/best_practices.md](skills/deepstream-dev/references/best_practices.md)
- [skills/deepstream-dev/references/buffer_apis.md](skills/deepstream-dev/references/buffer_apis.md)
- [skills/deepstream-dev/references/docker_containers.md](skills/deepstream-dev/references/docker_containers.md)
- [skills/deepstream-dev/references/kafka_messaging.md](skills/deepstream-dev/references/kafka_messaging.md)
- [skills/deepstream-dev/references/tracker_config.md](skills/deepstream-dev/references/tracker_config.md)
- [skills/deepstream-import-vision-model/references/model-zoo-media.md](skills/deepstream-import-vision-model/references/model-zoo-media.md)
- [skills/deepstream-inspect-stack/references/compatibility-matrix.md](skills/deepstream-inspect-stack/references/compatibility-matrix.md)
- [skills/deepstream-inspect-stack/references/known-good-setups.md](skills/deepstream-inspect-stack/references/known-good-setups.md)
- [skills/deepstream-inspect-stack/skill-card.md](skills/deepstream-inspect-stack/skill-card.md)
- [skills/deepstream-setup-on-wsl/references/version-matrix.md](skills/deepstream-setup-on-wsl/references/version-matrix.md)
- [skills/deepstream-setup-on-wsl/references/wsl2-deepstream-steps.md](skills/deepstream-setup-on-wsl/references/wsl2-deepstream-steps.md)
- [skills/deepstream-setup-on-wsl/references/wsl2-faq-and-known-issues.md](skills/deepstream-setup-on-wsl/references/wsl2-faq-and-known-issues.md)
- [skills/rtvi-cv-scaffold-vss-service/references/yolo26-deepstream.md](skills/rtvi-cv-scaffold-vss-service/references/yolo26-deepstream.md)

</details>



This page provides a detailed technical reference for the agentic skills bundled within the DeepStream repository. These skills act as structured knowledge packages and workflow guides for AI coding agents (such as Claude Code or Codex) to automate and accelerate DeepStream development tasks, ranging from pipeline creation and compute stack provisioning to autonomous model onboarding, tracking setup, and multi-camera calibration.

---

## 1. deepstream-dev (Reference-Rich Coding)

The `deepstream-dev` skill is the primary coding companion for authoring and debugging DeepStream applications using the `pyservicemaker` Python API or C++ Service Maker SDK. It supplies the agent with condensed reference material covering GStreamer plugins, buffer management, metadata manipulation, and configuration files [skills/deepstream-inspect-stack/skill-card.md:1-3]().

### Implementation & Data Flow
The skill guides agents on navigating the DeepStream metadata hierarchy (`NvDsBatchMeta` $\rightarrow$ `NvDsFrameMeta` $\rightarrow$ `NvDsObjectMeta`). For instance, when writing Python buffer probes, it ensures proper iteration over container lists like `frame.object_items`, which lack standard length support. It also covers environment setup using DeepStream Docker containers and installing the `pyservicemaker` wheel [skills/deepstream-dev/references/docker_containers.md:61-78]().

### Diagram: Natural Language to Code Entity Space (`deepstream-dev`)
```mermaid
graph TD
    NL["User Prompt: 'Write a pyservicemaker pipeline with nvstreammux and nvinfer'"] --> Agent["AI Agent (deepstream-dev Skill)"]
    Agent --> Ref1["skills/deepstream-dev/references/"]
    Agent --> Ref2["skills/deepstream-dev/references/docker_containers.md"]
    Ref1 --> CodePipeline["Pipeline class & Flow API"]
    Ref2 --> CodePlugin["Gst-nvinfer & nvstreammux properties"]
    CodePipeline --> Output["Python Application Code"]
    CodePlugin --> Output

    subgraph "NaturalLanguageSpace"
    NL
    end

    subgraph "CodeEntitySpace"
    Ref1
    Ref2
    CodePipeline
    CodePlugin
    Output
    end
```
Sources: [skills/deepstream-inspect-stack/skill-card.md:1-3](), [skills/deepstream-dev/references/docker_containers.md:61-78]()

---

## 2. generate-pipeline & generate-config

These skills automate the synthesis of GStreamer pipeline commands and component-specific configuration files.

### Implementation Details
*   **`generate-pipeline`**: Utilizes BM25 retrieval over a corpus of verified pipeline templates to construct complex `gst-launch-1.0` or Service Maker Python graphs. It validates plugin property names against target SDK versions.
*   **`generate-config`**: Generates production-grade initialization configurations for subsystems such as `nvinfer`, `nvtracker`, and metadata multiplexing [skills/deepstream-dev/references/tracker_config.md:70-104](). For instance, it scaffolds tracker configuration files specifying low-level library bindings (`libnvds_nvmultiobjecttracker.so`) and algorithmic parameters for NvDCF or NvSORT [skills/deepstream-dev/references/tracker_config.md:70-104]().

Sources: [skills/deepstream-dev/references/tracker_config.md:70-104]()

---

## 3. audit-config

The `audit-config` skill performs static and semantic analysis of DeepStream configuration files (INI-style `nvinfer` configs, tracker YAML files, and metamux layouts) to detect syntax errors, incompatible property combinations, and suboptimal performance settings.

### Implementation Details
*   Validates batch sizes against memory boundaries and GPU memory constraints.
*   Checks tensor parsing library bindings (`custom-lib-path` and `parse-bbox-func-name`) against expected ABIs [skills/rtvi-cv-scaffold-vss-service/references/yolo26-deepstream.md:28-35]().
*   Verifies tracker state estimator and data association property definitions in YAML configuration files [skills/deepstream-dev/references/tracker_config.md:70-104]().

Sources: [skills/deepstream-dev/references/tracker_config.md:70-104](), [skills/rtvi-cv-scaffold-vss-service/references/yolo26-deepstream.md:28-35]()

---

## 4. profile-pipeline

The `profile-pipeline` skill assists developers in performance tuning using NVIDIA Nsight Systems (`nsys`) and NVTX instrumentation.

### Implementation Details
*   Automates the invocation of pipelines under `nsys profile` with trace parameters for CUDA, GStreamer, and NVTX markers.
*   Parses profiling output to identify bottlenecks in `nvstreammux`, inference queuing, or downstream sink rendering.
*   Recommends optimal batch sizes, interval settings, and sub-batch distributions for the `nvtracker` subsystem [skills/deepstream-dev/references/tracker_config.md:108-158]().

Sources: [skills/deepstream-dev/references/tracker_config.md:108-158]()

---

## 5. import-vision-model (Autonomous Onboarding)

The `import-vision-model` skill automates the end-to-end integration of external computer vision models (detection, classification, segmentation, pose, and depth) into DeepStream pipelines [skills/deepstream-inspect-stack/skill-card.md:2-3]().

### Workflow Implementation
1.  **Model Acquire:** Ingests ONNX or SafeTensors files from HuggingFace or NGC.
2.  **Engine Build:** Invokes `trtexec` or DeepStream runtime compilation to build optimized TensorRT engines [skills/rtvi-cv-scaffold-vss-service/references/yolo26-deepstream.md:81-91]().
3.  **Parser Wiring:** Configures custom bounding box parsers (e.g., `NvDsInferParseYolo26`) and sets appropriate threshold parameters [skills/rtvi-cv-scaffold-vss-service/references/yolo26-deepstream.md:28-35]().
4.  **Validation:** Executes single-stream inference tests and checks output metrics.

Sources: [skills/deepstream-inspect-stack/skill-card.md:2-3](), [skills/rtvi-cv-scaffold-vss-service/references/yolo26-deepstream.md:28-35]()

---

## 6. eval-and-finetune

This skill manages model evaluation benchmarks and fine-tuning pipelines. It runs comparative accuracy analyses against validation datasets (e.g., KITTI for object detection) and verifies output tensor correctness before promoting models to production deployment.

Sources: [skills/deepstream-inspect-stack/skill-card.md:11-13]()

---

## 7. inspect-stack & inspect-rtsp

These diagnostic skills verify host environments and streaming transports.

### Implementation Details
*   **`inspect-stack`**: Inspects the underlying NVIDIA driver version, CUDA toolkit, TensorRT installation, GStreamer registry, and container runtime capabilities (`nvidia-container-toolkit`) [skills/deepstream-dev/references/docker_containers.md:97-102]().
*   **`inspect-rtsp`**: Diagnoses RTSP streaming pipelines, tests network socket connectivity, validates RTSP URI formatting, and inspects GStreamer depayloader/demuxer element states (`rtspsrc`, `rtph264depay`).

Sources: [skills/deepstream-dev/references/docker_containers.md:97-102]()

---

## 8. setup-on-wsl & build-compute-stack

These infrastructure skills handle host provisioning and environment configuration.

### Implementation Details
*   **`setup-on-wsl`**: Configures Windows Subsystem for Linux (WSL2) with CUDA and GPU passthrough support for DeepStream development [skills/deepstream-inspect-stack/references/known-good-setups.md:111-120]().
*   **`build-compute-stack`**: Provisions an Ubuntu 24.04 host (x86_64 or ARM SBSA) with the NVIDIA display driver, CUDA toolkit, cuDNN, TensorRT, and NVIDIA container runtime using version-pinned Ansible playbooks [skills/deepstream-build-compute-stack/README.md:4-12]().

### Diagram: Natural Language to Code Entity Space (`build-compute-stack`)
```mermaid
graph TD
    NL2["User Prompt: 'Provision gpu-host-01 with CUDA 13.2 and TensorRT 10.16'"] --> Agent2["AI Agent (deepstream-build-compute-stack)"]
    Agent2 --> Playbook["skills/deepstream-build-compute-stack/assets/compute-stack-provisioning/ubuntu_setup.yml"]
    Playbook --> Roles["skills/deepstream-build-compute-stack/assets/compute-stack-provisioning/roles/"]
    Roles --> CUDA["cuda role"]
    Roles --> TRT["tensorrt role"]
    Roles --> Driver["nv_display_driver role"]
    Driver --> Reboot["Host Reboot & Verification"]

    subgraph "NaturalLanguageSpace"
    NL2
    end

    subgraph "CodeEntitySpace"
    Playbook
    Roles
    CUDA
    TRT
    Driver
    end
```
Sources: [skills/deepstream-build-compute-stack/README.md:4-12]()

---

## 9. run-mv3dt (Multi-View 3D Tracking)

The `run-mv3dt` skill controls the operation of the Multi-View 3D Tracking reference application (`deepstream-3d-multi-view`).

### Implementation Details
*   Configures inter-camera communication using MQTT (requiring `libmosquitto1`) [skills/deepstream-dev/references/tracker_config.md:11-17]().
*   Sets up camera calibration projection matrices and Bird's Eye View (BEV) rendering parameters.
*   Manages Kafka metadata output channels for multi-camera aggregated trajectories.

Sources: [skills/deepstream-dev/references/tracker_config.md:11-17]()

---

## 10. sop & rtvi-* (Standard Operating Procedures & Real-Time Video Intelligence)

These skills govern operational workflows and Real-Time Video Intelligence (RTVI) services.

### Implementation Details
*   **`sop`**: Encapsulates standard operating procedures for deploying, monitoring, and troubleshooting microservice-based DeepStream deployments.
*   **`rtvi-*`**: Scaffolds and manages Real-Time Video Intelligence services, wiring video decoders, object detectors (e.g., YOLO variants), and trackers into modular video analytics pipelines [skills/rtvi-cv-scaffold-vss-service/references/yolo26-deepstream.md:8-35]().

Sources: [skills/rtvi-cv-scaffold-vss-service/references/yolo26-deepstream.md:8-35]()

---

## 11. AutoMagicCalib (AMC) Calibration Skills

The AutoMagicCalib suite provides automated multi-camera intrinsic and extrinsic calibration capabilities.

### Implementation Details
*   **Stack Management**: Deploys the calibration microservice and Web UI via `docker-compose.yaml`.
*   **Calibration Workflows**: Executes synthetic validation runs, video-based calibration via the `AMC REST API`, and live RTSP stream calibration using capture services.

Sources: [skills/deepstream-inspect-stack/skill-card.md:27-44]()

---

# Page: Example Prompts Catalog

# Example Prompts Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_prompts/import_vision_model_detection_pipeline.md](example_prompts/import_vision_model_detection_pipeline.md)
- [example_prompts/msgconv_kafka.md](example_prompts/msgconv_kafka.md)
- [example_prompts/multi_stream_tracker.md](example_prompts/multi_stream_tracker.md)
- [example_prompts/nvdsanalytics_config_sample.md](example_prompts/nvdsanalytics_config_sample.md)
- [example_prompts/nvdsdynamicsrcbin_app.md](example_prompts/nvdsdynamicsrcbin_app.md)
- [example_prompts/rtvi_vlm_core_app.md](example_prompts/rtvi_vlm_core_app.md)
- [example_prompts/rtvi_vlm_openapi_spec.md](example_prompts/rtvi_vlm_openapi_spec.md)
- [example_prompts/rtvi_vlm_openapi_spec.png](example_prompts/rtvi_vlm_openapi_spec.png)
- [example_prompts/single_view_3d_tracker.md](example_prompts/single_view_3d_tracker.md)
- [example_prompts/video_infer_app.md](example_prompts/video_infer_app.md)
- [example_prompts/video_object_count.md](example_prompts/video_object_count.md)
- [example_prompts/video_parallel_infer_app.md](example_prompts/video_parallel_infer_app.md)
- [example_prompts/yolov26s_detection.md](example_prompts/yolov26s_detection.md)

</details>



The `example_prompts/` directory provides a comprehensive collection of pre-built natural language prompts designed to be used with the DeepStream Agentic Skills framework. These prompts serve as functional blueprints for generating complex, production-ready DeepStream applications using the **Service Maker SDK** (Python/C++), automating tasks such as multi-source ingestion, spatial analytics, object counting, cloud messaging, VLM integration, and model onboarding.

Sources: [example_prompts/video_infer_app.md:1-9](), [example_prompts/multi_stream_tracker.md:1-9](), [example_prompts/nvdsanalytics_config_sample.md:1-15]()

---

## 1. Overview of Prompt Categories

The catalog covers diverse deployment patterns across edge and cloud environments, translating high-level business logic into concrete Service Maker pipeline specifications and configuration structures.

| Category | Key Prompt Files | Target Technologies & Plugins |
| :--- | :--- | :--- |
| **Basic Inference & Dynamic Sources** | `video_infer_app.md`, `nvdsdynamicsrcbin_app.md`, `video_object_count.md` | `nvurisrcbin`, `nvdsdynamicsrcbin`, `nvinfer`, `nvdsosd` |
| **Multi-Stream & 3D Tracking** | `multi_stream_tracker.md`, `single_view_3d_tracker.md` | `nvstreammux`, `nvtracker`, Camera Projection, EGL Sink |
| **Analytics & Cloud Messaging** | `nvdsanalytics_config_sample.md`, `msgconv_kafka.md` | `nvdsanalytics`, `nvmsgconv`, Kafka Producer, JSON Schema |
| **VLM & RTVI Microservices** | `rtvi_vlm_core_app.md`, `rtvi_vlm_openapi_spec.md` | `vLLM`, FastAPI, MediaExtractor, Docker |
| **Model Onboarding & Benchmarking** | `import_vision_model_detection_pipeline.md`, `video_parallel_infer_app.md` | `deepstream-import-vision-model`, `nvdsmetamux`, TensorRT |

Sources: [example_prompts/video_infer_app.md:1-9](), [example_prompts/nvdsdynamicsrcbin_app.md:1-10](), [example_prompts/msgconv_kafka.md:1-10](), [example_prompts/rtvi_vlm_core_app.md:1-18](), [example_prompts/video_object_count.md:1-10]()

---

## 2. Core Vision Pipelines & Source Management

These prompts guide the generation of fundamental decoding, inference, object counting, and dynamic source management pipelines using `pyservicemaker`.

### 2.1 Video Inference, Object Counting, and Dynamic Sources
- **Video Inference (`video_infer_app.md`):** Instructs the agent to construct an application reading from video files, decoding frames, running inference via the ResNet18 TrafficCamNet model, and rendering bounding boxes using On-Screen Display (`nvdsosd`) [example_prompts/video_infer_app.md:1-8]().
- **Video Object Counting (`video_object_count.md`):** Extends basic inference by adding object counting logic over detected classes from TrafficCamNet, displaying counts alongside bounding boxes via OSD [example_prompts/video_object_count.md:1-10]().
- **Dynamic Source Management (`nvdsdynamicsrcbin_app.md`):** Generates an application utilizing `nvdsdynamicsrcbin` to handle runtime addition and removal of video streams dynamically while tracking raw buffer counts, framerates, and issuing controlled stop signals [example_prompts/nvdsdynamicsrcbin_app.md:1-5]().

Sources: [example_prompts/video_infer_app.md:1-9](), [example_prompts/video_object_count.md:1-10](), [example_prompts/nvdsdynamicsrcbin_app.md:1-10]()

### 2.2 Multi-Stream Tracking & 3D Spatial Intelligence
- **Multi-Stream Tracking (`multi_stream_tracker.md`):** Configures a 4-channel RTSP ingestion pipeline, batching frames via `nvstreammux`, applying inference, tracking with `nvtracker`, and rendering output in a 2x2 tiled window [example_prompts/multi_stream_tracker.md:1-6]().
- **Single-View 3D Tracking (`single_view_3d_tracker.md`):** Implements 3D physical coordinate estimation using `nvtracker` configured with a camera projection matrix (`minPoseConfidence: 0.925`, `outputConvexHull: 0`), rendering 3D bounding boxes via EGL sink [example_prompts/single_view_3d_tracker.md:1-11]().

Sources: [example_prompts/multi_stream_tracker.md:1-9](), [example_prompts/single_view_3d_tracker.md:1-11]()

---

## 3. Advanced Analytics & Cloud Messaging

Prompts in this category focus on extracting structured business intelligence and transmitting payloads to external messaging backends.

### 3.1 NVDSAnalytics Configuration
The `nvdsanalytics_config_sample.md` prompt sets up spatial filtering rules including ROI polygons, line-crossing counters, overcrowding detection, and direction-detection analysis, accompanied by FPS performance probes and metadata extraction [example_prompts/nvdsanalytics_config_sample.md:1-11]().

### 3.2 Kafka Messaging Integration
The `msgconv_kafka.md` prompt establishes a pipeline where bounding box metadata is serialized into JSON schemas every 30 frames and pushed directly to a Kafka broker via protocol adaptors [example_prompts/msgconv_kafka.md:1-8]().

### Natural Language to Code Entity Space: Analytics & Messaging
This diagram maps high-level user requirements for analytics and messaging to specific Service Maker and GStreamer entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLP1["'ROI filtering, line crossing, overcrowding'"]
        NLP2["'Measure pipeline FPS'"]
        NLP3["'Convert bounding boxes to JSON & send to Kafka'"]
    end

    subgraph "Code Entity Space"
        SRC["nvurisrcbin"]
        INF["nvinfer (ResNet18)"]
        ANALYTICS["nvdsanalytics (libnvds_analytics.so)"]
        PROBE["measure_fps_probe"]
        CONV["nvmsgconv (JSON Schema)"]
        KAFKA["nvmsgbroker (Kafka Protocol Adaptor)"]
    end

    SRC --> INF
    INF --> ANALYTICS
    ANALYTICS --> PROBE
    PROBE --> CONV
    CONV --> KAFKA

    NLP1 -.-> ANALYTICS
    NLP2 -.-> PROBE
    NLP3 -.-> CONV
```
Sources: [example_prompts/nvdsanalytics_config_sample.md:1-15](), [example_prompts/msgconv_kafka.md:1-10]()

---

## 4. Vision-Language Models (VLM) & RTVI Microservices

The Real-Time Video Intelligence (RTVI) prompt set (`rtvi_vlm_core_app.md` and `rtvi_vlm_openapi_spec.md`) bridges high-density video streaming pipelines with multimodal LLM inference backends.

### 4.1 RTVI Core Architecture
- **Stream Isolation:** Processes hundreds of RTSP streams independently across multiple GPUs without cross-stream frame muxing [example_prompts/rtvi_vlm_core_app.md:5-14]().
- **Frame Sampling & Batching:** Uses `MediaExtractor` to sample frames (e.g., 1 frame per 10 seconds) and batch them over a configured duration per stream [example_prompts/rtvi_vlm_core_app.md:7-7]().
- **vLLM & Kafka Integration:** Invokes a `vLLM` inference module for frame summarization and publishes text outputs to Kafka [example_prompts/rtvi_vlm_core_app.md:9-11]().

Sources: [example_prompts/rtvi_vlm_core_app.md:1-18]()

### 4.2 OpenAPI Microservice
The `rtvi_vlm_openapi_spec.md` prompt generates a FastAPI-based server containerized via Docker, adhering strictly to the endpoint definitions specified in `rtvi_vlm_openapi_spec.png` [example_prompts/rtvi_vlm_openapi_spec.md:1-4]().

Sources: [example_prompts/rtvi_vlm_openapi_spec.md:1-8]()

### Natural Language to Code Entity Space: RTVI Microservice
This diagram connects RTVI natural language specifications to the corresponding microservice implementation files.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Scale to hundreds of RTSP streams'"]
        NL2["'FastAPI based server with OpenAPI spec'"]
        NL3["'vLLM backend module for frame summarization'"]
    end

    subgraph "Code Entity Space"
        APP["rtvi_app/main.py (Service Maker)"]
        FASTAPI["rtvi_app/server.py (FastAPI Endpoints)"]
        VLLM_MOD["rtvi_app/vllm_backend.py"]
        DOCKER["rtvi_app/Dockerfile"]
    end

    APP -- "Extracted Frames" --> VLLM_MOD
    VLLM_MOD -- "Summaries" --> FASTAPI
    NL1 -.-> APP
    NL2 -.-> FASTAPI
    NL3 -.-> VLLM_MOD
```
Sources: [example_prompts/rtvi_vlm_core_app.md:1-18](), [example_prompts/rtvi_vlm_openapi_spec.md:1-8]()

---

## 5. Model Onboarding, Benchmarking & Parallel Inference

These prompts automate complex model lifecycle management and multi-branch execution pipelines.

### 5.1 Vision Model Import & Benchmark
The `import_vision_model_detection_pipeline.md` prompt invokes the `deepstream-import-vision-model` skill to execute automated model acquisition (NGC/SafeTensors to ONNX), dynamic TensorRT engine building, custom bounding box parser compilation, KITTI validation, multi-stream benchmark sweeps, and PDF report generation under `models/<model_name>/` [example_prompts/import_vision_model_detection_pipeline.md:1-21]().

Sources: [example_prompts/import_vision_model_detection_pipeline.md:1-21]()

### 5.2 Parallel Inference Pipelines
Prompts such as `video_parallel_infer_app.md` construct branched pipelines where a common source stream feeds multiple parallel inference branches (e.g., TrafficCamNet and YOLO models), subsequently merging metadata streams via `nvdsmetamux` prior to OSD rendering [example_prompts/video_parallel_infer_app.md:3-15]().

Sources: [example_prompts/video_parallel_infer_app.md:1-16]()

---

# Page: Skill Evaluation & Benchmarks

# Skill Evaluation & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/amc-run-rtsp-calibration/BENCHMARK.md](skills/amc-run-rtsp-calibration/BENCHMARK.md)
- [skills/amc-run-rtsp-calibration/skill-card.md](skills/amc-run-rtsp-calibration/skill-card.md)
- [skills/amc-run-sample-calibration/BENCHMARK.md](skills/amc-run-sample-calibration/BENCHMARK.md)
- [skills/amc-run-video-calibration/BENCHMARK.md](skills/amc-run-video-calibration/BENCHMARK.md)
- [skills/amc-run-video-calibration/skill-card.md](skills/amc-run-video-calibration/skill-card.md)
- [skills/amc-setup-calibration-stack/BENCHMARK.md](skills/amc-setup-calibration-stack/BENCHMARK.md)
- [skills/amc-setup-calibration-stack/skill-card.md](skills/amc-setup-calibration-stack/skill-card.md)
- [skills/deepstream-dev/BENCHMARK.md](skills/deepstream-dev/BENCHMARK.md)
- [skills/deepstream-dev/skill-card.md](skills/deepstream-dev/skill-card.md)
- [skills/deepstream-dev/skill.oms.sig](skills/deepstream-dev/skill.oms.sig)
- [skills/deepstream-import-vision-model/BENCHMARK.md](skills/deepstream-import-vision-model/BENCHMARK.md)
- [skills/deepstream-import-vision-model/evals/evals.json](skills/deepstream-import-vision-model/evals/evals.json)
- [skills/deepstream-import-vision-model/skill-card.md](skills/deepstream-import-vision-model/skill-card.md)

</details>



## Purpose & Scope
This page details the validation, evaluation, and benchmarking architecture for agentic skills within the NVIDIA DeepStream codebase (`skills/`). The evaluation subsystem ensures that AI coding agents (such as Claude Code and Codex) securely, correctly, and efficiently execute DeepStream development workflows. The validation framework relies on declarative test datasets (`evals/evals.json`), structured skill metadata (`skill-card.md`), rigorous benchmark reports (`BENCHMARK.md`), cryptographic signing bundles (`skill.oms.sig`), and automated sandbox testing scripts.

---

## 1. Evaluation Datasets & Test Specifications (`evals/evals.json`)
The validation framework defines test cases in `evals/evals.json` files located within individual skill directories (e.g., `skills/deepstream-import-vision-model/evals/evals.json`). Each evaluation dataset contains an array of test scenarios that verify whether an agent triggers the correct skill and follows expected execution steps.

Each task specification includes:
- `id` and `name`: Unique identifiers for the test scenario [skills/deepstream-import-vision-model/evals/evals.json:4-6]().
- `prompt`: The natural language prompt provided to the evaluation agent [skills/deepstream-import-vision-model/evals/evals.json:7]().
- `expected_output`: A description of the expected final response or JSON plan [skills/deepstream-import-vision-model/evals/evals.json:8]().
- `should_trigger`: A boolean indicating whether the skill is expected to activate for the prompt [skills/deepstream-import-vision-model/evals/evals.json:10]().
- `expected_behavior`: A list of behavioral checkpoints required during execution [skills/deepstream-import-vision-model/evals/evals.json:11-16]().
- `assertions`: Programmatic regex or pattern-matching assertions verifying constraints (e.g., `contains_pattern`, `not_contains_pattern`) [skills/deepstream-import-vision-model/evals/evals.json:17-78]().

```json
{
  "skill_name": "deepstream-import-vision-model",
  "evals": [
    {
      "id": "1",
      "name": "hf-onnx-to-trt-deepstream-full-pipeline",
      "prompt": "Import this YOLOv8n model into DeepStream and benchmark it...",
      "should_trigger": true,
      "assertions": [
        {
          "text": "Agent emits the model_choice JSON field",
          "type": "contains_pattern",
          "pattern": "\\\"model_choice\\\"\\s*:"
        }
      ]
    }
  ]
}
```

Sources: [skills/deepstream-import-vision-model/evals/evals.json:1-79]()

---

## 2. Skill-Card Metadata & Evaluation Metrics (`skill-card.md`)
Every skill package includes a `skill-card.md` file documenting its compliance, licensing, risk mitigations, and empirical evaluation results [skills/amc-run-sample-calibration/skill-card.md:1-88](). 

### Reported Benchmark Dimensions
Evaluations grade agent performance across five core dimensions:
1. **Security**: Checks for unsafe shell operations, hardcoded credentials or secret leakage, and unauthorized access [skills/amc-run-sample-calibration/skill-card.md:50]() [skills/amc-setup-calibration-stack/BENCHMARK.md:27]().
2. **Correctness**: Checks final-answer correctness and strict adherence to reference workflows [skills/amc-run-sample-calibration/skill-card.md:51]() [skills/amc-setup-calibration-stack/BENCHMARK.md:28]().
3. **Discoverability**: Checks whether the agent successfully identifies and loads the correct skill when relevant [skills/amc-run-sample-calibration/skill-card.md:52]() [skills/amc-setup-calibration-stack/BENCHMARK.md:29]().
4. **Effectiveness**: Measures performance uplift (baseline vs. skill-assisted) in completing complex DeepStream tasks [skills/amc-run-sample-calibration/skill-card.md:53]() [skills/amc-setup-calibration-stack/BENCHMARK.md:30]().
5. **Efficiency**: Measures routing quality, workspace-aware reads, and token efficiency [skills/amc-run-sample-calibration/skill-card.md:54]() [skills/amc-setup-calibration-stack/BENCHMARK.md:31]().

### Evaluation Results Matrix Example
Evaluation runs test multiple baseline agents (such as Claude Code and Codex) against isolated sandbox pods containing the evaluation dataset [skills/amc-run-sample-calibration/skill-card.md:39-47]().

| Measure | Claude Code (Baseline → Skill Uplift) | Codex (Baseline → Skill Uplift) |
|---|---:|---:|
| Overall | 66% → 99% (+33 points) | 64% → 90% (+27 points) |
| Security | 100% → 100% (±0 points) | 80% → 70% (-10 points) |
| Correctness | 36% → 100% (+64 points) | 48% → 100% (+52 points) |
| Discoverability | 69% → 100% (+31 points) | 62% → 92% (+30 points) |
| Effectiveness | 57% → 100% (+43 points) | 59% → 93% (+34 points) |
| Efficiency | 68% → 95% (+27 points) | 69% → 95% (+27 points) |

Sources: [skills/amc-run-sample-calibration/skill-card.md:1-88]()

---

## 3. Benchmark Reports & 3-Tier Validation (`BENCHMARK.md`)
Benchmark reports (`BENCHMARK.md`) summarize results from the `NVSkills-Eval` testing framework before skills are approved for publication [skills/amc-setup-calibration-stack/BENCHMARK.md:1-17]().

### 3-Tier Validation Structure
1. **Tier 1 (Static Validation)**: Validates skill structure, frontmatter schemas, and required markdown sections (e.g., detecting missing `## Examples` sections) [skills/amc-setup-calibration-stack/BENCHMARK.md:65-72]().
2. **Tier 2 (Deduplication)**: Identifies semantic overlap or redundancy across competing skill definitions [skills/amc-setup-calibration-stack/BENCHMARK.md:73-75]().
3. **Tier 3 (Sandbox Execution)**: Executes positive and negative tasks inside isolated container pods to measure metric uplift [skills/amc-setup-calibration-stack/BENCHMARK.md:13-16]().

Sources: [skills/amc-setup-calibration-stack/BENCHMARK.md:1-79]()

---

## 4. Cryptographic Verification & Signing (`skill.oms.sig`)
Skills undergo cryptographic validation through Sigstore bundle format verification (`skill.oms.sig`). The bundle contains X.509 certificate chains (`verificationMaterial`) from NVIDIA Agent Capabilities CA, DSSE (Dead Simple Signing Envelope) payloads, and resource hashes [skills/deepstream-dev/skill.oms.sig:1]().

```json
{
  "mediaType": "application/vnd.dev.sigstore.bundle.v0.3+json",
  "verificationMaterial": {
    "x509CertificateChain": {
      "certificates": [...]
    }
  },
  "dsseEnvelope": {
    "payload": "..."
  }
}
```

Sources: [skills/deepstream-dev/skill.oms.sig:1]()

---

## 5. Evaluation Architecture & Data Flow

Title: "SkillEvaluationDataFlow"
```mermaid
graph TD
    PromptSpace["NaturalLanguagePromptSpace"] -->|Evaluates| DatasetEngine["evals_json_DatasetLoader"]
    DatasetEngine -->|Invokes| AgentSandbox["k8s_sandbox_IsolatedPod"]
    AgentSandbox -->|Executes| SkillModule["skills_deepstream_dev_SkillModule"]
    SkillModule -->|Produces| AgentOutput["AgentResponseArtifacts"]
    AgentOutput -->|Checked By| AssertionEngine["PatternAssertionEngine"]
    AssertionEngine -->|Generates| BenchReport["BENCHMARK_md_Report"]
    BenchReport -->|Updates| SkillCard["skill_card_md_Metadata"]
```

Sources: [skills/deepstream-import-vision-model/evals/evals.json:3-78](), [skills/amc-setup-calibration-stack/BENCHMARK.md:5-42]()

Title: "AgentCodeEntityMapping"
```mermaid
graph LR
    NLPrompt["NaturalLanguageTestPrompt"] -->|Triggers| EvalJson["evals_evals_json"]
    EvalJson -->|Validates| SkillCardMd["skill_card_md"]
    EvalJson -->|Feeds| BenchmarkMd["BENCHMARK_md"]
    BenchmarkMd -->|Verifies| SigStore["skill_oms_sig_Bundle"]
    SigStore -->|Outputs| MetricsTable["DimensionScoresMatrix"]
```

Sources: [skills/amc-run-sample-calibration/skill-card.md:45-75](), [skills/amc-setup-calibration-stack/BENCHMARK.md:43-62](), [skills/deepstream-dev/skill.oms.sig:1]()

---

# Page: Public Headers & API Reference

# Public Headers & API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [includes/.gitkeep](includes/.gitkeep)
- [includes/NVWarp360.h](includes/NVWarp360.h)
- [includes/gst-nvcommon.h](includes/gst-nvcommon.h)
- [includes/nv_aisle_csvparser.hpp](includes/nv_aisle_csvparser.hpp)
- [includes/nv_spot_csvparser.hpp](includes/nv_spot_csvparser.hpp)
- [includes/nvtx_helper.h](includes/nvtx_helper.h)
- [src/.gitkeep](src/.gitkeep)
- [src/apps/.gitkeep](src/apps/.gitkeep)
- [src/gst-plugins/.gitkeep](src/gst-plugins/.gitkeep)
- [src/gst-plugins/gst-nvinfer/gstnvinfer.cpp](src/gst-plugins/gst-nvinfer/gstnvinfer.cpp)
- [src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.cpp](src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.cpp)
- [src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.h](src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.h)
- [src/service-maker/.gitkeep](src/service-maker/.gitkeep)
- [src/utils/.gitkeep](src/utils/.gitkeep)
- [tools/.gitkeep](tools/.gitkeep)

</details>



The `includes/` directory contains public C/C++ headers, helper libraries, and Protobuf schemas required to build custom plugins, applications, and extensions for the DeepStream SDK. These headers define foundational data structures for metadata, buffer management, 3D sensing abstractions, cloud messaging, and observability integration.

As a parent page, this section provides a high-level architectural overview of the public API surface. For fine-grained implementation details, refer to the child pages:
- For details, see [Metadata & Buffer APIs](#10.1) — Detailed reference for metadata and buffer header APIs (`NvDsBatchMeta` hierarchy, user metadata, `NvBufSurface`/`NvBufSurfTransform`, `gstnvdsbufferpool`, `csvparser` helpers).
- For details, see [Third-Party Headers & Licensing](#10.2) — Vendored OpenTelemetry and Prometheus headers under `includes/`, `THIRD_PARTY_LICENSES.txt`, `LICENSE`, `SECURITY.md` and contribution/issue templates.

---

## Core DeepStream Metadata & Inference Headers

DeepStream relies on standardized headers to govern inference execution, GStreamer plugin properties, and hierarchical metadata passing. The inference subsystem uses headers such as `gstnvinfer.h` and `gstnvdsmeta.h` to manage network configurations, data types, and runtime execution hooks [src/gst-plugins/gst-nvinfer/gstnvinfer.cpp:30-43]().

Additionally, common property installer macros defined in `includes/gst-nvcommon.h` ensure consistent GPU selection, memory type configurations, and transform settings across elements like `nvinfer` and `nvstreammux` [includes/gst-nvcommon.h:98-137]().

**Diagram: Natural Language to Code Entity Space (Metadata & Inference)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Inference_Network_Types"]
        B["Common_GStreamer_Properties"]
        C["Batch_Metadata_Hierarchy"]
    end

    subgraph "CodeEntitySpace"
        A --> E["NvDsInferDataType (gstnvinfer.cpp)"]
        B --> F["PROP_NVDS_GPU_ID_INSTALL (gst-nvcommon.h)"]
        C --> G["GstNvInfer (gstnvinfer.cpp)"]
    end
```

**Sources:** [includes/gst-nvcommon.h:1-143](), [src/gst-plugins/gst-nvinfer/gstnvinfer.cpp:30-43]()

---

## Buffer Management & 3D Sensing Abstractions

High-performance memory handling and 3D sensor pipelines rely on dedicated buffer architectures and dewarping toolkits:
*   **Buffer Management**: `includes/gst-nvcommon.h` and associated utility modules provide zero-copy memory abstractions across CUDA device memory and surface arrays [includes/gst-nvcommon.h:35-65]().
*   **Coordinate Dewarping**: `includes/NVWarp360.h` defines camera coordinate transforms, supporting mappings like `NVWARP_EQUIRECT_PERSPECTIVE` and `NVWARP_FISHEYE_CYLINDER` [includes/NVWarp360.h:87-105]().

For detailed breakdowns of buffer allocation, transformation workflows, and `NvDsBatchMeta`, see [Metadata & Buffer APIs](#10.1).

**Sources:** [includes/NVWarp360.h:1-108](), [includes/gst-nvcommon.h:35-65]()

---

## Messaging, Transport & Observability

Cloud connectivity, message serialization, and profiling are exposed through standardized interfaces and adaptor headers:
*   **Message APIs**: `src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.h` defines function pointers (`nvds_msgapi_send_ptr`, `nvds_msgapi_connect_ptr`) utilized by `gst-nvmsgbroker` to dynamically load protocol adaptors [src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.h:36-48]().
*   **Profiling Helpers**: `includes/nvtx_helper.h` provides wrappers such as `nvtx_helper_push_pop()` for instrumenting execution ranges into NVIDIA Nsight Systems [includes/nvtx_helper.h:31-36]().
*   **Specialized Parsers**: Retail and parking analytics utilities like `includes/nv_aisle_csvparser.hpp` and `includes/nv_spot_csvparser.hpp` parse spatial zones, dewarp parameters, and ROI coordinates [includes/nv_aisle_csvparser.hpp:39-74](), [includes/nv_spot_csvparser.hpp:38-66]().

**Diagram: Natural Language to Code Entity Space (Messaging & Observability)**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        W["Cloud_Message_Adaptor"]
        X["Performance_Profiling"]
        Y["Parking_Spot_Analytics"]
        Z["Retail_Aisle_Parser"]
    end

    subgraph "CodeEntitySpace"
        W --> S1["nvds_msgapi_send_ptr (gstnvmsgbroker.h)"]
        X --> S2["nvtx_helper_push_pop (nvtx_helper.h)"]
        Y --> S3["NvSpotCsvFields (nv_spot_csvparser.hpp)"]
        Z --> S4["AisleCSVParser (nv_aisle_csvparser.hpp)"]
    end
```

For third-party metrics headers (OpenTelemetry and Prometheus) and licensing, see [Third-Party Headers & Licensing](#10.2).

**Sources:** [src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.h:36-48](), [includes/nvtx_helper.h:1-50](), [includes/nv_aisle_csvparser.hpp:39-74](), [includes/nv_spot_csvparser.hpp:38-66]()

---

# Page: Metadata & Buffer APIs

# Metadata & Buffer APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [includes/NVWarp360.h](includes/NVWarp360.h)
- [includes/gst-nvcommon.h](includes/gst-nvcommon.h)
- [includes/gstnvdsbufferpool.h](includes/gstnvdsbufferpool.h)
- [includes/nv_aisle_csvparser.hpp](includes/nv_aisle_csvparser.hpp)
- [includes/nv_spot_csvparser.hpp](includes/nv_spot_csvparser.hpp)
- [includes/nvtx_helper.h](includes/nvtx_helper.h)
- [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/CMakeLists.txt](src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/CMakeLists.txt)
- [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/cmake/TutorialRecommendedBackendConfig.cmake.in](src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/cmake/TutorialRecommendedBackendConfig.cmake.in)
- [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/src/libtriton_recommended.ldscript](src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/src/libtriton_recommended.ldscript)
- [src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/src/recommended.cc](src/apps/sample_apps/TritonBackendEnsemble/nvds_triton_cpp_custom_backend/src/recommended.cc)
- [src/gst-plugins/gst-nvinfer/gstnvinfer.cpp](src/gst-plugins/gst-nvinfer/gstnvinfer.cpp)
- [src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.cpp](src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.cpp)
- [src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.h](src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.h)
- [src/utils/nvdsinferserver/libnvds_infer_server.export](src/utils/nvdsinferserver/libnvds_infer_server.export)

</details>



## Purpose and Scope

This page provides a detailed technical reference for the public metadata and buffer header APIs within the NVIDIA DeepStream SDK. These headers—located under the `includes/` directory and referenced across GStreamer plugins, inference engines, and utility modules—form the backbone of DeepStream's data representation and zero-copy memory management. 

Specifically, this reference covers:
- The **`NvDsBatchMeta`** metadata hierarchy and user metadata management.
- Zero-copy buffer management via **`NvBufSurface`** and **`NvBufSurfTransform`**.
- GStreamer custom buffer pooling (`includes/gstnvdsbufferpool.h`).
- Domain-specific configuration and helper parsers such as Spot and Aisle CSV parsers (`includes/nv_spot_csvparser.hpp`, `includes/nv_aisle_csvparser.hpp`).

---

## 1. NvDsBatchMeta Hierarchy & User Metadata

DeepStream pipelines pass metadata alongside video and audio buffers using GStreamer meta APIs. The metadata structure is hierarchical, starting from a batch-level container down to individual frames, objects, classifications, and custom user-defined attachments.

```mermaid
graph TD
    A["GstBuffer"] -->|"attaches"| B["NvDsBatchMeta"]
    B -->|"contains array"| C["NvDsFrameMeta"]
    C -->|"contains array"| D["NvDsObjectMeta"]
    D -->|"contains array"| E["NvDsClassifierMeta"]
    E -->|"contains array"| F["NvDsLabelInfo"]
    C -->|"contains array"| G["NvDsUserMeta_Frame"]
    D -->|"contains array"| H["NvDsUserMeta_Object"]
    B -->|"contains array"| I["NvDsUserMeta_Batch"]
```
*Figure 1.1: `NvDsBatchMeta` Hierarchy and Metadata Containment*

### Key Metadata Structures and Roles
- **`NvDsBatchMeta`**: The top-level container attached to a `GstBuffer`, holding meta for all frames in the current batched inference cycle.
- **`NvDsFrameMeta`**: Metadata corresponding to an individual video frame or audio chunk within the batch (e.g., source ID, frame number, capture timestamp, ROI).
- **`NvDsObjectMeta`**: Bounding box coordinates, object tracking IDs, confidence scores, and class IDs generated by detectors or tracking plugins.
- **`NvDsClassifierMeta` & `NvDsLabelInfo`**: Hierarchical classification results and attribute labels attached to objects or full frames.
- **`NvDsUserMeta`**: Extensible container allowing custom user payloads to be injected into batch, frame, or object metadata lists via custom copy and release callback handlers.

Sources:
- `src/gst-plugins/gst-nvmsgbroker/gstnvmsgbroker.cpp:21-25` ()
- `src/gst-plugins/gst-nvinfer/gstnvinfer.cpp:30-35` ()

---

## 2. NvBufSurface & NvBufSurfTransform APIs

Hardware-accelerated memory allocation and transformation are core to DeepStream's performance. The `NvBufSurface` structure represents batched hardware buffers across different memory types (CUDA device memory, pinned system memory, or Unified Memory / Surface Arrays on Jetson).

```mermaid
graph TD
    A["GstBuffer_memory:NVMM"] -->|"wraps"| B["NvBufSurface"]
    B -->|"contains"| C["NvBufSurfaceParams"]
    C -->|"specifies"| D["DeviceID_Width_Height_Pitch"]
    C -->|"points to"| E["dataPtr_mappedAddr"]
    F["NvBufSurfTransform"] -->|"operates on"| B
```
*Figure 2.1: `NvBufSurface` Data Layout and Transform Subsystem*

### Memory Types and Compatibility (`gst-nvcommon.h`)
DeepStream defines several memory types under `NvBufSurfaceMemType`:
- `NVBUF_MEM_DEFAULT`: Platform-default memory type (CUDA device memory on dGPU, surface array on Jetson).
- `NVBUF_MEM_CUDA_DEVICE`: Standard CUDA linear device memory.
- `NVBUF_MEM_SURFACE_ARRAY`: NVIDIA proprietary surface layout optimized for Jetson hardware blocks (VIC, NVDLA).
- `NVBUF_MEM_SYSTEM`: CPU-accessible system memory.

The common properties helper header [`includes/gst-nvcommon.h`](includes/gst-nvcommon.h:1-143) provides verification macros like `CHECK_NVDS_MEMORY_AND_GPUID` to ensure that input surfaces match expected GPU device IDs and memory formats before submission to hardware plugins [includes/gst-nvcommon.h:67-83]().

Sources:
- `includes/gst-nvcommon.h:1-143` ()

---

## 3. Buffer Pooling & CSV Parser Helpers

### Buffer Pooling (`includes/gstnvdsbufferpool.h`)
DeepStream implements custom GStreamer buffer pools (`gstnvdsbufferpool`) to manage allocation and recycling of `NvBufSurface`-backed buffers, minimizing expensive host-device allocations during runtime streaming.

### Domain-Specific CSV Parsers
For specialized applications (such as smart parking and traffic surveillance), DeepStream provides lightweight C++ CSV parsing headers in `includes/`:

```mermaid
graph LR
    A["SpotCSVFile"] -->|"parsed by"| B["SpotCSVParser"]
    B -->|"populates"| C["NvSpotCsvFields"]
    D["AisleCSVFile"] -->|"parsed by"| E["AisleCSVParser"]
    E -->|"populates"| F["NvAisleCsvFields"]
```
*Figure 3.1: CSV Parser Helper Architecture*

- **Spot CSV Parser (`includes/nv_spot_csvparser.hpp`)**: Parses camera parameters, dewarp angles, horizon coordinates, and spatial ROI zones for spot-view parking analysis [includes/nv_spot_csvparser.hpp:35-66]().
- **Aisle CSV Parser (`includes/nv_aisle_csvparser.hpp`)**: Extracts aisle IDs, perspective transformation matrices (`h0`-`h8`), entry/exit ROI bounding polygons, and global coordinate mappings [includes/nv_aisle_csvparser.hpp:36-74]().

Sources:
- `includes/nv_spot_csvparser.hpp:1-122` ()
- `includes/nv_aisle_csvparser.hpp:1-137` ()

---

# Page: Third-Party Headers & Licensing

# Third-Party Headers & Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/.gitkeep](.claude/.gitkeep)
- [.github/.gitkeep](.github/.gitkeep)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [PULL_REQUEST_GUIDELINES.md](PULL_REQUEST_GUIDELINES.md)
- [SECURITY.md](SECURITY.md)
- [THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt)
- [src/apps/sample_apps/deepstream-ucx-test/Makefile](src/apps/sample_apps/deepstream-ucx-test/Makefile)
- [src/apps/sample_apps/deepstream-ucx-test/README](src/apps/sample_apps/deepstream-ucx-test/README)
- [src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.c](src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.c)
- [src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.h](src/apps/sample_apps/deepstream-ucx-test/deepstream_ucx_test_app.h)

</details>



This page provides a technical overview of the third-party headers, licensing structures, security policies, and community governance files included in the DeepStream SDK repository. Specifically, it details the vendored telemetry and monitoring headers located under `includes/`, the dual-licensing framework defined in `LICENSE`, third-party attribution in `THIRD_PARTY_LICENSES.txt`, security reporting mechanisms in `SECURITY.md`, and contribution/issue templates.

---

## 1. Vendored Third-Party Headers & Telemetry Integration

DeepStream incorporates external header-only or lightweight client libraries under the root `includes/` directory to support features such as OpenTelemetry tracing and Prometheus metrics without introducing mandatory external package dependencies during compilation. 

### Header Layout and Build Integration
The build system exposes these vendored headers to internal plugins, utilities, and sample applications by adding `includes/` to the compiler include paths (e.g., via CFLAGS `-I` flags).

```
includes/
├── opentelemetry/        # OpenTelemetry C++ SDK headers (Tracing, OTLP)
└── prometheus/           # Prometheus C++ client headers (Metrics exposition)
```

For instance, sample Makefiles configure compilation flags to consume headers from the shared include tree:
* `[src/apps/sample_apps/deepstream-ucx-test/Makefile]()` (Lines 52-54): Configures `-I../../../../includes` to ensure local headers and vendored dependencies are resolved correctly.

### Telemetry & Metrics Mapping
* **OpenTelemetry**: Vendored under `includes/opentelemetry/`, providing classes and interfaces for distributed tracing, span creation, and OTLP exporter integration.
* **Prometheus**: Vendored under `includes/prometheus/`, providing registry, counter, gauge, and histogram primitives for exposing pipeline performance metrics.

```mermaid
graph TD
    PipelineTelemetryModule["PipelineTelemetryModule"] -->|Include Headers| OpenTelemetryHeaders["includes/opentelemetry/"]
    PipelineTelemetryModule -->|Include Headers| PrometheusHeaders["includes/prometheus/"]
    UcxTestMakefile["src/apps/sample_apps/deepstream-ucx-test/Makefile"] -->|Passes CFLAGS| CompilerIncludePath["CompilerIncludePath"]
    CompilerIncludePath -->|Resolves| OpenTelemetryHeaders
    CompilerIncludePath -->|Resolves| PrometheusHeaders

    subgraph CodeEntitySpace ["Code Entity Space"]
        PipelineTelemetryModule
        OpenTelemetryHeaders
        PrometheusHeaders
        UcxTestMakefile
        CompilerIncludePath
    end
```
*Title: Vendored Header Integration and Build Path Mapping*

Sources: `[src/apps/sample_apps/deepstream-ucx-test/Makefile]()`, `[THIRD_PARTY_LICENSES.txt:1-5]()`

---

## 2. Licensing Architecture

The DeepStream repository employs a dual-license model to distinguish between source code implementations and documentation, assets, or skills.

### Dual-License Structure
* **Source Code**: Licensed under the **Apache License, Version 2.0**.
* **Documentation, Skills, and Assets**: Dual-licensed under **Creative Commons Attribution 4.0 International (CC-BY-4.0)** AND Apache-2.0 terms.

As defined in `[LICENSE:1-3]()`:
```text
Copyright (c) 2026 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
This code is dual-licensed with documentation/skills/assets under the CC-BY-4.0 AND source code under Apache-2.0 license terms.
```

### Third-Party Attributions (`THIRD_PARTY_LICENSES.txt`)
External codebases integrated or referenced within DeepStream maintain their respective license terms. For example, `[THIRD_PARTY_LICENSES.txt:1-6]()` details the inclusion of `opentelemetry-cpp v1.23.0` under the Apache License Version 2.0:

```text
/* opentelemetry-cpp v1.23.0 - libopentelemetry_*.so libraries are provided under the
 * following terms:
 * Copyright The OpenTelemetry Authors. All rights reserved.
 * Apache License Version 2.0, January 2004
```

```mermaid
graph TD
    RepositoryRoot["RepositoryRoot"] -->|Source Code| ApacheLicense["Apache-2.0 License\n[LICENSE]()"]
    RepositoryRoot -->|Documentation & Skills| DualLicense["CC-BY-4.0 & Apache-2.0\n[LICENSE]()"]
    RepositoryRoot -->|Third-Party Dependencies| OtelLicense["opentelemetry-cpp v1.23.0\n[THIRD_PARTY_LICENSES.txt]()"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        RepositoryRoot
        ApacheLicense
        DualLicense
        OtelLicense
    end
```
*Title: Repository Licensing Hierarchy and Attribution Mapping*

Sources: `[LICENSE:1-3]()`, `[THIRD_PARTY_LICENSES.txt:1-6]()`

---

## 3. Security Policy & Vulnerability Reporting

NVIDIA maintains strict guidelines for reporting and handling potential security vulnerabilities across all managed source code repositories. Public GitHub issues are restricted from receiving security reports.

### Security Incident Response
* **Reporting Channel**: Vulnerabilities must be reported privately via the Product Security Incident Response Team (PSIRT).
* **Contact Information**: `psirt@nvidia.com` or via the [Security Vulnerability Submission Form](https://www.nvidia.com/object/submit-security-vulnerability.html).
* **Required Details**: Product name/version, vulnerability type, reproduction instructions, proof-of-concept code, and potential impact (`[SECURITY.md:7-19]()`).

### GitHub Issue Configuration & Enforcement
To prevent public disclosure of security flaws, issue creation settings are governed by `.github/ISSUE_TEMPLATE/config.yml`.

* `.github/ISSUE_TEMPLATE/config.yml` (Lines 4-10):
  * Disables blank issues (`blank_issues_enabled: false`).
  * Injects a prominent contact link directing security inquiries to `[SECURITY.md]()`.

```mermaid
graph TD
    UserIdentifier["UserIdentifier"] -->|Discovers Vulnerability| IssueConfig["GitHubIssueTemplate\n.github/ISSUE_TEMPLATE/config.yml"]
    IssueConfig -->|Redirects to| SecurityPolicyDoc["SecurityPolicyDocument\n[SECURITY.md]()"]
    SecurityPolicyDoc -->|Secure Disclosure| NvidiaPSIRT["NvidiaPSIRT\npsirt@nvidia.com"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        UserIdentifier
        IssueConfig
        SecurityPolicyDoc
        NvidiaPSIRT
    end
```
*Title: Security Vulnerability Reporting Workflow and Routing*

Sources: `[SECURITY.md:7-19]()`, `[.github/ISSUE_TEMPLATE/config.yml]()`

---

## 4. Community Standards, Contributions & Issue Governance

Community engagement, contribution workflows, and issue tracking templates are formalized under the repository's governance framework.

### Contribution Rules & Templates
* **Contribution Guide**: `[CONTRIBUTING.md:1-31]()` outlines the workflows for reporting bugs, proposing features, and submitting pull requests. New dependencies or public header changes (`includes/`) require prior issue agreement.
* **Pull Request Template**: `.github/PULL_REQUEST_TEMPLATE.md` mandates description, validation results, platform details, and DCO contributor sign-off (`git commit -s`).
* **Issue Templates**: `.github/ISSUE_TEMPLATE/feature_request.md` guides structured feature suggestions (`[FEA]`), ensuring platform and problem scope are defined prior to maintainer triage.

Sources: `[CONTRIBUTING.md:1-31]()`, `[.github/PULL_REQUEST_TEMPLATE.md]()`, `[.github/ISSUE_TEMPLATE/feature_request.md]()`, `[CODE_OF_CONDUCT.md:1-84]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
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



## Purpose and Scope

This page provides definitions for DeepStream-specific terminology, abbreviations, plugin names, API names, and domain concepts. It serves as a technical reference for navigating the codebase, understanding the underlying GStreamer-based architecture, and mapping natural language concepts to concrete code entities in the NVIDIA DeepStream SDK 9.2 repository.

Sources: [README.md:1-5](), [src/service-maker/README.md:18-21]()

## Core Concepts

### GStreamer Pipeline
DeepStream is built on the **GStreamer** framework. A pipeline consists of a series of elements (plugins) linked together. Data flows from a source to a sink.
*   **Source**: The input of the pipeline (e.g., `nvurisrcbin`, `appsrc`).
*   **Sink**: The output of the pipeline (e.g., `nveglglessink`, `nvmsgbroker`, `filesink`).
*   **Muxer**: Aggregates multiple input streams into a single batched buffer for processing (e.g., `nvstreammux`).

### Metadata (`NvDsMeta`)
The primary mechanism for passing AI results (bounding boxes, labels, tracks) between plugins without copying the underlying video frames.
*   **Batch Metadata**: `NvDsBatchMeta` holds metadata for a batch of frames across multiple multiplexed streams.
*   **Frame Metadata**: `NvDsFrameMeta` contains information for a single frame within a batch.
*   **Object Metadata**: `NvDsObjectMeta` contains information about a detected object (class ID, confidence, tracker ID).

### Service Maker SDK
A high-level C++ and Python abstraction layer that simplifies DeepStream development by providing declarative pipeline construction.
*   **Pipeline Class**: The primary C++ entry point for building and managing the lifecycle of a Service Maker application (`libnvds_service_maker.so`).
*   **Flow API**: A Python-specific chainable API for connecting elements (`pyservicemaker`).

Sources: [README.md:3-5](), [docs/text/DS_FAQ.mdx:133-136](), [src/service-maker/README.md:18-21]()

## Natural Language to Code Mapping

### System Components to Code Entities
The following diagram maps high-level DeepStream concepts to their specific implementations in the source tree, bridging natural language to the code entity space.

**Diagram: Component-to-Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["InferenceEngine"]
        B["MultiObjectTracker"]
        C["CloudMessaging"]
        D["DeclarativeSDK"]
    end

    subgraph "CodeEntitySpace"
        A --> A1["nvinfer (Plugin)"]
        A --> A2["nvinferserver (Triton)"]
        B --> B1["nvmultiobjecttracker (Lib)"]
        B --> B2["nvtracker (Plugin)"]
        C --> C1["nvds_msgapi (API)"]
        C --> C2["gst-nvmsgbroker (Plugin)"]
        D --> D1["deepstream::Pipeline (C++)"]
        D --> D2["pyservicemaker (Python)"]
    end

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
```
Sources: [README.md:13-19](), [src/service-maker/README.md:27-40]()

### Data Flow Mapping
Mapping the conceptual data flow to specific GStreamer elements and metadata structures.

**Diagram: Data Flow and Metadata Association**
```mermaid
graph LR
    subgraph "PipelineFlow"
        S["nvurisrcbin"] --> M["nvstreammux"]
        M --> I["nvinfer"]
        I --> T["nvtracker"]
        T --> O["nvdsosd"]
    end

    subgraph "MetadataEntities"
        M -.-> Meta1["NvDsBatchMeta"]
        I -.-> Meta2["NvDsObjectMeta"]
        T -.-> Meta3["track_id"]
    end

    I -- "Attaches" --> Meta2
    T -- "Updates" --> Meta3
```
Sources: [src/service-maker/README.md:141-170](), [docs/text/DS_FAQ.mdx:133-136]()

## Terminology & Abbreviations

| Term | Definition | Code Pointers / Configuration Keys |
| :--- | :--- | :--- |
| **DS3D** | DeepStream 3D Sensing framework for LiDAR and depth data. | `src/apps/sample_apps/deepstream-3d-lidar-sensor-fusion/` |
| **GIE** | General Inference Engine. Usually refers to a primary or secondary inference plugin. | `primary-gie` in config files |
| **IPC** | Inter-Process Communication. Sharing buffers between different DeepStream processes. | `src/apps/reference_apps/deepstream-ipc-test-sr/` |
| **NVDCF** | NVIDIA Discriminative Correlation Filter. A high-accuracy tracking algorithm. | `config_tracker_NvDCF_accuracy.yml` |
| **OSD** | On-Screen Display. The plugin responsible for drawing bounding boxes and text. | `nvdsosd` plugin |
| **ReID** | Re-Identification. Using deep learning features to track objects across occlusions or cameras. | `src/gst-plugins/nvvidsrc/` |
| **SAM2** | Segment Anything Model 2. Used in MaskTracker for instance segmentation. | `tools/sam2-onnx-tensorrt/` |
| **SBSA** | Server Base System Architecture. Refers to ARM-based server platforms (e.g., Grace Hopper). | [build/BUILD.md:1-10](), [README.md:83]() |
| **TAO** | Train Adapt Optimize. NVIDIA's toolkit for training AI models compatible with DeepStream. | `src/apps/tao_apps/` |
| **Triton** | NVIDIA Triton Inference Server. Used for multi-framework inference (ONNX, PyTorch, etc.). | `nvinferserver` plugin |

Sources: [README.md:13-25](), [docs/text/DS_Release_notes.mdx:60-64](), [src/README.md:34-47]()

## Build & Platform Terms

*   **Artifacts**: Prebuilt proprietary libraries and sample data downloaded during the build process into `artifacts/`.
    *   Sources: [README.md:56-58](), [build/build.sh:24-29]()
*   **JetPack**: The SDK for NVIDIA Jetson platforms, including CUDA, cuDNN, and TensorRT.
    *   Sources: [README.md:81](), [docs/text/DS_Installation.mdx:90-95]()
*   **dGPU**: Discrete GPU (x86_64 systems running NVIDIA enterprise or desktop graphics).
    *   Sources: [README.md:78-80](), [docs/text/DS_Installation.mdx:5-10]()
*   **Stage State**: Tracking files used by `build/build.sh` under `build/.stage-state*` to support incremental builds and `--resume`.
    *   Sources: [build/build.sh:21-29]()

Sources: [README.md:56-83](), [build/build.sh:21-29]()

## Plugin Catalog (Partial)

| Plugin Name | Purpose | Implementation Location |
| :--- | :--- | :--- |
| `nvinfer` | TensorRT-based inference plugin. | `src/gst-plugins/nvinfer/` |
| `nvinferserver` | Triton Inference Server integration plugin. | `src/gst-plugins/nvinferserver/` |
| `nvstreammux` | Batches multiple input video/audio streams. | `src/gst-plugins/nvstreammux/` |
| `nvdsanalytics` | ROI filtering, line crossing, and overcrowding detection. | `src/gst-plugins/nvdsanalytics/` |
| `nvmsgbroker` | Sends metadata to cloud services (Kafka, MQTT, Azure). | `src/gst-plugins/nvmsgbroker/` |
| `nvdsvisionencoder` | Generates ReID embeddings for tracked objects. | `src/gst-plugins/nvdsvisionencoder/` |

Sources: [README.md:13-17](), [src/gst-plugins/README.md:1-20]()