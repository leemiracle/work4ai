<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/DeepStream · page 2 Core Pipeline Architecture · fetched 2026-11-22 -->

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

