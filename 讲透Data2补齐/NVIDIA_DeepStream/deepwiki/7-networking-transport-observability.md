<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/DeepStream · page 7 Networking, Transport & Observability · fetched 2026-11-22 -->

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

