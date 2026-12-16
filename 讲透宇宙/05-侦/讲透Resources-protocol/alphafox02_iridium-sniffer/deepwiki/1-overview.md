<!-- source: DeepWiki mcp.deepwiki.com · repo alphafox02/iridium-sniffer · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [README.md](README.md)
- [iridium.h](iridium.h)
- [test-configurations.sh](test-configurations.sh)

</details>



`iridium-sniffer` is a standalone, high-performance Iridium satellite burst detector and demodulator written in C. It serves as a lightweight alternative to `gr-iridium`, eliminating the dependency on GNU Radio while maintaining full compatibility with the `iridium-toolkit` ecosystem [README.md:3-3]().

The system is designed for both real-time capture via various SDR backends (HackRF, BladeRF, USRP, etc.) and offline processing of IQ recordings [README.md:5-5](). It features a multi-threaded DSP pipeline optimized with SIMD kernels (AVX2, SSE4.2, NEON) and optional GPU acceleration for high-bandwidth burst detection [README.md:23-24]().

### Key Capabilities

*   **Integrated Decoding:** Unlike legacy pipelines that require external Python scripts, `iridium-sniffer` includes built-in decoders for IRA, IBC, and IDA frames, as well as ACARS/SBD extraction [README.md:9-9]().
*   **Visualization:** An embedded web map provides real-time Leaflet.js visualization of decoded ring alert positions and active satellites [README.md:7-7]().
*   **Network Interoperability:** Supports ZMQ PUB/SUB for multi-consumer setups and VITA 49 (VRT) for remote SDR ingestion [README.md:25-26]().
*   **Enhanced Signal Processing:** Employs Gardner timing recovery and Chase soft-decision BCH decoding to improve performance on weak signals [README.md:19-19](), [ARCHITECTURE.md:63-63]().

---

### System Data Flow

The following diagram illustrates the transition from physical signal ingestion to high-level protocol decoding, mapping logical stages to their primary implementation files.

**Signal to Data Pipeline**

```mermaid
graph TD
    subgraph "Ingestion Layer"
        A["SDR Hardware / IQ File"] -- "int8/int16/float IQ" --> B["spewer_thread (main.c)"]
        B -- "sample_buf_t" --> C["burst_detector_thread (burst_detect.c)"]
    end

    subgraph "DSP Layer"
        C -- "burst_queue" --> D["downmix_worker_thread (burst_downmix.c)"]
        D -- "frame_queue" --> E["frame_consumer_thread (qpsk_demod.c)"]
    end

    subgraph "Decoding & Output Layer"
        E -- "demod_frame_t" --> F["frame_decode.c (IRA/IBC)"]
        E -- "demod_frame_t" --> G["ida_decode.c (IDA/SBD)"]
        F --> H["web_map.c / doppler_pos.c"]
        G --> I["sbd_acars.c / gsmtap.c"]
    end

    style A stroke-dasharray: 5 5
    style H stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
```
**Sources:** [ARCHITECTURE.md:5-86](), [main.c:92-102]()

---

### Major Subsystems

The application is structured into five primary functional blocks that operate concurrently to ensure real-time performance at sample rates up to 12 MHz.

| Subsystem | Primary Code Entities | Role |
| :--- | :--- | :--- |
| **Ingest** | `sdr.h`, `vita49.c`, `sigmf.c` | Abstraction of hardware and network sources into normalized IQ buffers. |
| **Detection** | `burst_detect.c`, `simd_kernels.h` | FFT-based sliding window detection with adaptive noise floor estimation. |
| **Downmix** | `burst_downmix.c`, `fir_filter.c` | CFO correction, decimation, and matched filtering of individual bursts. |
| **Demod** | `qpsk_demod.c`, `rotator.h` | Timing recovery (Gardner), PLL-based phase tracking, and DQPSK demodulation. |
| **Protocol** | `frame_decode.c`, `ida_decode.c` | BCH error correction, de-interleaving, and reassembly of Iridium messages. |

**Sources:** [ARCHITECTURE.md:88-123](), [iridium.h:1-54]()

---

### Component Relationship Diagram

This diagram maps the high-level functional concepts to the specific C files and data structures that manage them within the codebase.

**Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Concept"
        SDR["SDR Input"]
        FFT["Burst Detection"]
        SYNC["Timing/Sync"]
        MSG["Protocol Decoding"]
    end

    subgraph "Code Entity Space"
        SDR_C["sdr.h / soapysdr.c"]
        DET_C["burst_detector_t (burst_detect.h)"]
        DOWN_C["downmix_frame_t (burst_downmix.h)"]
        DEC_C["ida_decode.h / sbd_acars.h"]
    end

    SDR -.-> SDR_C
    FFT -.-> DET_C
    SYNC -.-> DOWN_C
    MSG -.-> DEC_C

    SDR_C -->|"push_samples()"| DET_C
    DET_C -->|"burst_t"| DOWN_C
    DOWN_C -->|"demod_frame_t"| DEC_C
```
**Sources:** [ARCHITECTURE.md:18-31](), [sdr.h:123-123](), [burst_downmix.c:96-96]()

---

### Navigation

This wiki is organized into detailed guides for specific aspects of the system:

*   **[Getting Started](#1.1)**: Instructions for building the project on x86 and ARM (Pi 5), handling FFTW wisdom, and managing dependencies like `libacars-2`.
*   **[Command-Line Reference](#1.2)**: Detailed documentation of all CLI flags, including tuning parameters for the `burst_detector` and `qpsk_demod` stages.
*   **[Hardware Setup Examples](#1.3)**: Specific configurations and gain settings for HackRF, BladeRF, USRP, and other supported devices.

For a deep dive into the internal logic, see the **Core Architecture** section, which details the threading model and DSP implementation.

---

