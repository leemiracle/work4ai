<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/DeepStream · page 11 Glossary · fetched 2026-11-22 -->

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