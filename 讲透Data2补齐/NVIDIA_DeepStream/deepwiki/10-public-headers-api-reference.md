<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/DeepStream · page 10 Public Headers & API Reference · fetched 2026-11-22 -->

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

