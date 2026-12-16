<!-- source: DeepWiki mcp.deepwiki.com · repo alphafox02/iridium-sniffer · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [iridium.h](iridium.h)
- [main.c](main.c)
- [test-configurations.sh](test-configurations.sh)

</details>



The `iridium-sniffer` architecture is designed as a high-performance, multi-threaded DSP pipeline. It replaces the heavy GNU Radio dependency of `gr-iridium` with a streamlined C implementation utilizing a producer-consumer model. The system is optimized for real-time processing of 10 MHz bandwidths on modern CPUs and GPUs, employing SIMD kernels and plugin-based acceleration.

### High-Level Pipeline Overview

The pipeline consists of five primary stages, each decoupled by blocking queues to maximize throughput and minimize latency. Samples are ingested from various sources (SDR hardware, IQ files, or network streams) and flow through detection, downmixing, and demodulation before being serialized to the output.

High-Level Data Flow:
```mermaid
graph LR
    subgraph Ingestion ["Ingestion (SDR/File/Net)"]
        A["spewer_thread / sdr_callback"]
    end

    subgraph Detection ["Burst Detection"]
        B["burst_detector_thread"]
    end

    subgraph Downmix ["Downmix Workers (N Threads)"]
        C["burst_downmix_thread"]
    end

    subgraph Demod ["Demod & Decode"]
        D["frame_consumer_thread"]
    end

    subgraph Output ["Output & Stats"]
        E["output_thread"]
        F["stats_thread"]
    end

    A -- "samples_queue" --> B
    B -- "burst_queue" --> C
    C -- "frame_queue" --> D
    D -- "Internal Call" --> E
    D -.-> F
    
    Sources: [ARCHITECTURE.md:5-86](), [main.c:1220-1350]()
```

---

### Threading and Queue Model
The system utilizes three primary `blocking_queue_t` structures to manage data flow between threads. This design allows the "Downmix Workers" to scale across multiple CPU cores, which is necessary because downmixing and matched filtering are the most computationally expensive stages.

*   **samples_queue**: Transfers raw IQ buffers from the ingestion thread to the burst detector.
*   **burst_queue**: Contains extracted bursts (time, frequency, and raw samples) for the worker pool.
*   **frame_queue**: Holds demodulated symbols and metadata ready for serialization or protocol decoding.

For details, see [Threading and Queue Model](#2.1).

Sources: [main.c:90-95](), [ARCHITECTURE.md:18-31]()

---

### Pipeline Stages

#### 1. Burst Detection
The `burst_detector_thread` performs a sliding FFT on the incoming 10 MHz stream. It maintains an adaptive noise floor using a circular history of FFT frames and identifies bursts using a threshold/hysteresis state machine. When a burst is detected, a slice of the IQ ring buffer is extracted and pushed to the `burst_queue`. This stage can be accelerated via GPU plugins (OpenCL/Vulkan).

For details, see [Burst Detection](#2.2).

Sources: [burst_detect.c:1-50](), [ARCHITECTURE.md:11-16]()

#### 2. Burst Downmixing and Matched Filtering
A pool of worker threads (defaulting to 4) pulls individual bursts from the `burst_queue`. Each worker performs:
*   **Coarse CFO Correction**: Shifting the burst to baseband.
*   **Decimation**: Reducing the sample rate to 250 kHz (10 symbols per sample).
*   **Sync Correlation**: Identifying the Unique Word (UW) for Uplink or Downlink.
*   **Matched Filtering**: Applying a Root-Raised Cosine (RRC) filter.

For details, see [Burst Downmixing and Matched Filtering](#2.3).

Sources: [burst_downmix.c:1-100](), [ARCHITECTURE.md:20-29]()

#### 3. QPSK Demodulation and Frame Output
The `frame_consumer_thread` takes the filtered symbols and performs fine timing recovery (Gardner), phase synchronization (PLL), and DQPSK demodulation. The resulting bits are then passed to the output stage. If enabled, the system performs inline protocol decoding (IRA/IBC/IDA) to feed the web map or ACARS decoders.

For details, see [QPSK Demodulation and Frame Output](#2.4).

Sources: [qpsk_demod.c:1-40](), [ARCHITECTURE.md:33-40]()

---

### Code Entity Mapping

The following diagram maps the logical pipeline stages to the specific C files and data structures that implement them.

Entity Association Diagram:
```mermaid
graph TD
    subgraph "Input Space"
        SDR["SDR Backends (hackrf.c, usrp.c, etc.)"]
        V49["vita49.c (VITA 49 UDP)"]
    end

    subgraph "Processing Space"
        BD["burst_detect.c"]
        BM["burst_downmix.c"]
        QD["qpsk_demod.c"]
    end

    subgraph "Data Structures"
        BQ["burst_t (Burst metadata)"]
        DF["downmix_frame_t (Symbols)"]
        RF["demod_frame_t (Bits)"]
    end

    SDR --> BD
    V49 --> BD
    BD -- "Creates" --> BQ
    BQ -- "Processed by" --> BM
    BM -- "Creates" --> DF
    DF -- "Processed by" --> QD
    QD -- "Creates" --> RF
    
    Sources: [main.c:46-60](), [ARCHITECTURE.md:90-115]()
```

### System Component Interactions

| Component | Code Reference | Responsibility |
| :--- | :--- | :--- |
| **FFTW Locking** | [fftw_lock.h:34-34]() | Manages `fftw_planner_mutex` for thread-safe FFT plan creation. |
| **SIMD Dispatch** | [simd_kernels.h:110-110]() | Runtime selection of AVX2, SSE4.2, or NEON kernels. |
| **SDR Abstraction** | [sdr.h:1-20]() | Provides `sample_buf_t` and `push_samples` interface for all inputs. |
| **Protocol Logic** | [iridium.h:1-54]() | Defines constants like `IR_SYMBOLS_PER_SECOND` (25k) and `IR_UW_DL`. |

Sources: [main.c:66-68](), [ARCHITECTURE.md:110-123]()

---

